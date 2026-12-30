
import logging
import time
from datetime import datetime, timezone

from sqlalchemy import select

from celery_app import celery_app
from database import SessionLocal
from models import Job
from tasks import release_job, MAX_ATTEMPTS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("recovery")



def recover_jobs():
    now = datetime.now(timezone.utc)

    with SessionLocal() as db:
        job_ids = db.scalars(
            select(Job.id).where(
                Job.status.in_(["queued", "processing"])
            )
        ).all()

    for job_id in job_ids:
        try:
            should_enqueue = False

            with SessionLocal.begin() as db:
                job = db.scalar(
                    select(Job)
                    .where(Job.id == job_id)
                    .with_for_update()
                )

                if not job:
                    continue

                if job.status == "processing":
                    if (
                        job.lease_expires_at
                        and job.lease_expires_at > now
                    ):
                        continue

                    job.status = "queued"
                    job.lease_token = None
                    job.lease_expires_at = None

                if job.status != "queued":
                    continue

                if job.attempts >= MAX_ATTEMPTS:
                    from models import User, CreditTransaction

                    user = db.scalar(
                        select(User)
                        .where(User.id == job.user_id)
                        .with_for_update()
                    )

                    user.reserved_credits -= job.credit_cost
                    user.available_credits += job.credit_cost
                    job.status = "failed"

                    db.add(CreditTransaction(
                        user_id=user.id,
                        job_id=job.id,
                        action="release",
                        amount=job.credit_cost
                    ))
                else:
                    should_enqueue = True

            if should_enqueue:
                celery_app.send_task(
                    "generate_video",
                    args=[job_id]
                )
                logger.info("Dispatched job %s", job_id)

        except Exception:
            logger.exception(
                "Recovery error for job %s", job_id
            )



if __name__ == "__main__":
    logger.info("Recovery service started")

    while True:
        recover_jobs()
        time.sleep(15)
