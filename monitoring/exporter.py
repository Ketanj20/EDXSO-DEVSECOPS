
import os
import time
import logging

from sqlalchemy import create_engine, text
from redis import Redis
from prometheus_client import (
    Gauge, start_http_server
)

logging.basicConfig(level=logging.INFO)

engine = create_engine(
    os.environ["DATABASE_URL"],
    pool_pre_ping=True
)

redis = Redis.from_url(os.environ["REDIS_URL"])

QUEUED = Gauge(
    "edxso_jobs_queued",
    "Number of queued jobs in PostgreSQL"
)

PROCESSING = Gauge(
    "edxso_jobs_processing",
    "Number of processing jobs"
)

FAILED = Gauge(
    "edxso_jobs_failed_total_db",
    "Total failed jobs recorded in PostgreSQL"
)

COMPLETED = Gauge(
    "edxso_jobs_completed_total_db",
    "Total completed jobs recorded in PostgreSQL"
)

REDIS_QUEUE = Gauge(
    "edxso_redis_queue_length",
    "Number of waiting messages in Redis Celery queue"
)

REDIS_UP = Gauge(
    "edxso_redis_up",
    "Redis connectivity status"
)

WORKER_UP = Gauge(
    "edxso_worker_up",
    "Whether at least one Celery worker responds"
)


def collect():
    with engine.connect() as conn:
        rows = conn.execute(text("""
            SELECT status, COUNT(*)
            FROM jobs
            GROUP BY status
        """)).fetchall()

    counts = dict(rows)

    QUEUED.set(counts.get("queued", 0))
    PROCESSING.set(counts.get("processing", 0))
    FAILED.set(counts.get("failed", 0))
    COMPLETED.set(counts.get("completed", 0))

    try:
        redis.ping()
        REDIS_UP.set(1)
        REDIS_QUEUE.set(redis.llen("celery"))
    except Exception:
        REDIS_UP.set(0)
        REDIS_QUEUE.set(0)

    try:
        from celery import Celery

        app = Celery(
            "monitor",
            broker=os.environ["REDIS_URL"]
        )
        replies = app.control.inspect(
            timeout=3
        ).ping()

        WORKER_UP.set(1 if replies else 0)
    except Exception:
        WORKER_UP.set(0)


if __name__ == "__main__":
    start_http_server(9100)
    logging.info("Metrics exporter listening on 9100")

    while True:
        try:
            collect()
        except Exception:
            logging.exception("Metrics collection failed")

        time.sleep(10)
