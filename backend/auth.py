
import os
import hmac
import hashlib
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy import select

from database import SessionLocal
from models import User

security = HTTPBasic()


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
                db.add(User(
                    username=username,
                    password_hash=hash_password(password),
                    available_credits=100
                ))


def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security)
):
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
        return user.id
