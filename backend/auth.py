
import os
import hmac
import hashlib
import threading
import time
from collections import OrderedDict
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from redis import Redis
from redis.exceptions import RedisError
from sqlalchemy import select

from database import SessionLocal
from models import User

security = HTTPBasic()
_AUTH_CACHE_TTL_SECONDS = int(
    os.getenv("AUTH_CACHE_TTL_SECONDS", "300")
)
_AUTH_CACHE_MAX_ENTRIES = int(
    os.getenv("AUTH_CACHE_MAX_ENTRIES", "1024")
)
_AUTH_CACHE_SECRET = os.urandom(32)
_AUTH_CACHE = OrderedDict()
_AUTH_CACHE_LOCK = threading.Lock()
_AUTH_REDIS = Redis.from_url(
    os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2
)


def _credential_cache_key(username, password):
    credential = f"{username}\0{password}".encode()
    return hmac.new(
        _AUTH_CACHE_SECRET,
        credential,
        hashlib.sha256
    ).digest()


def _get_cached_user_id(username, password):
    key = _credential_cache_key(username, password)
    redis_key = f"auth:user:{key.hex()}"

    try:
        cached_user_id = _AUTH_REDIS.get(redis_key)
        if cached_user_id:
            return cached_user_id
    except RedisError:
        pass

    now = time.monotonic()

    with _AUTH_CACHE_LOCK:
        cached = _AUTH_CACHE.get(key)
        if not cached:
            return None

        user_id, expires_at = cached
        if expires_at <= now:
            del _AUTH_CACHE[key]
            return None

        _AUTH_CACHE.move_to_end(key)
        return user_id


def _cache_user_id(username, password, user_id):
    key = _credential_cache_key(username, password)
    expires_at = time.monotonic() + _AUTH_CACHE_TTL_SECONDS
    redis_key = f"auth:user:{key.hex()}"

    try:
        _AUTH_REDIS.setex(
            redis_key,
            _AUTH_CACHE_TTL_SECONDS,
            str(user_id)
        )
    except RedisError:
        pass

    with _AUTH_CACHE_LOCK:
        _AUTH_CACHE[key] = (user_id, expires_at)
        _AUTH_CACHE.move_to_end(key)

        while len(_AUTH_CACHE) > _AUTH_CACHE_MAX_ENTRIES:
            _AUTH_CACHE.popitem(last=False)


def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, 600000
    )
    return salt.hex() + ":" + digest.hex()


def verify_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split(":")
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode(),
            bytes.fromhex(salt_hex), 600000
        )
        return hmac.compare_digest(
            actual, bytes.fromhex(digest_hex)
        )
    except (ValueError, TypeError):
        return False


def seed_users():
    with SessionLocal.begin() as db:
        for username, env_name in [
            ("alice", "DEMO_ALICE_PASSWORD"),
            ("bob", "DEMO_BOB_PASSWORD"),
        ]:
            password = os.environ[env_name]
            existing = db.scalar(
                select(User).where(User.username == username)
            )
            if not existing:
                user = User(
                    username=username,
                    password_hash=hash_password(password),
                    available_credits=100
                )
                db.add(user)
                db.flush()
            elif not verify_password(password, existing.password_hash):
                existing.password_hash = hash_password(password)
                user = existing
            else:
                user = existing

            _cache_user_id(username, password, user.id)


def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security)
):
    cached_user_id = _get_cached_user_id(
        credentials.username,
        credentials.password
    )
    if cached_user_id is not None:
        return cached_user_id

    with SessionLocal() as db:
        user = db.scalar(
            select(User).where(
                User.username == credentials.username
            )
        )
        if not user or not verify_password(
            credentials.password, user.password_hash
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid credentials",
                headers={"WWW-Authenticate": "Basic"}
            )

        _cache_user_id(
            credentials.username,
            credentials.password,
            user.id
        )
        return user.id
