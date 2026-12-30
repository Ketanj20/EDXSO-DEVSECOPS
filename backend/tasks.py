
import logging
import os
import random
import time
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from celery_app import celery_app
from database import SessionLocal
from models import Job, User, CreditTransaction

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3
LEASE_SECONDS = 180


def utcnow():
    return datetime.now(timezone.utc)


def release_job(job_id):
    """Fail a job and release its reserved credits once."""
    with SessionLocal.begin() as db:
        job = db.scalar(
            select(Job)
            .where(Job.id == job_id)
            .with_for_update()
        )

        if not job or job.status in ("completed", "failed"):
            return False

        user = db.scalar(
            select(User)
            .where(User.id == job.user_id)
            .with_for_update()
        )

        user.reserved_credits -= job.credit_cost
        user.available_credits += job.credit_cost

        job.status = "failed"
        job.lease_token = None
        job.lease_expires_at = None

        db.add(CreditTransaction(
            user_id=user.id,
            job_id=job.id,
            action="release",
            amount=job.credit_cost
        ))

        return True


@celery_app.task(bind=True, name="generate_video")
def generate_video_task(self, job_id):
    token = str(uuid.uuid4())

    # Claim the job atomically.
    with SessionLocal.begin() as db:
        job = db.scalar(
            select(Job)
            .where(Job.id == job_id)
            .with_for_update()
        )

        if not job:
            return {"status": "not_found"}

        if job.status != "queued":
            return {"status": "not_claimable"}

        if job.attempts >= MAX_ATTEMPTS:
            return {"status": "attempt_limit_reached"}

        job.status = "processing"
        job.attempts += 1
        job.lease_token = token
        job.lease_expires_at = utcnow() + timedelta(
            seconds=LEASE_SECONDS
        )

        attempt = job.attempts

    logger.warning(
        "job_started job_id=%s attempt=%s",
        job_id, attempt
    )

    try:
        # Simulate video generation.
        duration = random.randint(30, 90)
        time.sleep(duration)

        # Controlled failure injection for local testing.
        if (
            os.getenv("SIMULATE_FAILURE") == "true"
            and attempt == 1
        ):
            raise RuntimeError(
                "Simulated generation failure"
            )

        with SessionLocal.begin() as db:
            job = db.scalar(
                select(Job)
                .where(Job.id == job_id)
                .with_for_update()
            )

            # Reject results from stale workers.
            if (
                not job
                or job.status != "processing"
                or job.lease_token != token
                or job.lease_expires_at <= utcnow()
            ):
                return {"status": "stale_attempt"}

            user = db.scalar(
                select(User)
                .where(User.id == job.user_id)
                .with_for_update()
            )

            user.reserved_credits -= job.credit_cost

            job.status = "completed"
            job.result_url = (
                f"/demo/videos/{job_id}.mp4"
            )
            job.lease_token = None
            job.lease_expires_at = None

            db.add(CreditTransaction(
                user_id=user.id,
                job_id=job.id,
                action="charge",
                amount=job.credit_cost
            ))

        logger.warning(
            "job_completed job_id=%s",
            job_id
        )

        return {
            "status": "completed",
            "job_id": job_id
        }

    except Exception:
        logger.exception(
            "job_attempt_failed job_id=%s",
            job_id
        )

        with SessionLocal.begin() as db:
            job = db.scalar(
                select(Job)
                .where(Job.id == job_id)
                .with_for_update()
            )

            if (
                job
                and job.status == "processing"
                and job.lease_token == token
            ):
                # Recovery service will retry it.
                # A failed final attempt releases credits.
                
            
                    job.status = "queued"
                    job.lease_token = None
                    job.lease_expires_at = None
                    should_release = False
            


        return {
            "status": "attempt_failed",
            "job_id": job_id
        }
