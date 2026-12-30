
import os

from fastapi import HTTPException
from redis import Redis
from redis.exceptions import RedisError

redis_client = Redis.from_url(
    os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2
)

MAX_REQUESTS = 5
WINDOW_SECONDS = 60

RATE_LIMIT_SCRIPT = """
local count = redis.call('INCR', KEYS[1])

if count == 1 then
    redis.call('EXPIRE', KEYS[1], ARGV[1])
end

local ttl = redis.call('TTL', KEYS[1])
return {count, ttl}
"""


def check_rate_limit(user_id: str):
    key = f"rate_limit:generate:{user_id}"

    try:
        count, ttl = redis_client.eval(
            RATE_LIMIT_SCRIPT,
            1,
            key,
            WINDOW_SECONDS
        )
    except RedisError:
        # Fail closed: don't allow unlimited
        # generation when Redis is unavailable.
        raise HTTPException(
            status_code=503,
            detail="Rate limiter temporarily unavailable"
        )

    if count > MAX_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Try again later.",
            headers={
                "Retry-After": str(max(1, ttl))
            }
        )
