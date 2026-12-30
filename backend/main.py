from metrics import MetricsMiddleware, metrics_endpoint
from security import SecurityHeadersMiddleware
from rate_limit import check_rate_limit
from contextlib import asynccontextmanager
from fastapi import (
    FastAPI, Depends, HTTPException, Header
)
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database import Base, engine, SessionLocal
from models import User, Job, CreditTransaction
from auth import get_current_user, seed_users
from tasks import generate_video_task, release_job


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    seed_users()
    yield


app = FastAPI(
    title="EDXSO Video Generation API",
    lifespan=lifespan
)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/credits")
def get_credits(user_id: str = Depends(get_current_user)):
    with SessionLocal() as db:
        user = db.get(User, user_id)
        return {
            "available": user.available_credits,
            "reserved": user.reserved_credits
        }


@app.post("/api/generate", status_code=202)
def generate(
    idempotency_key: str = Header(
        min_length=8, max_length=128
    ),
    user_id: str = Depends(get_current_user)
):
    
    job_id = None
    existing_job = None

    check_rate_limit(user_id)

    try:
        with SessionLocal.begin() as db:
            user = db.scalar(
                select(User).where(User.id == user_id)
                .with_for_update()
            )

            existing = db.scalar(
                select(Job).where(
                    Job.user_id == user_id,
                    Job.idempotency_key == idempotency_key
                )
            )

            if existing:
                existing_job = {
                    "job_id": existing.id,
                    "status": existing.status
                }
            else:
                if user.available_credits < 10:
                    raise HTTPException(
                        status_code=402,
                        detail="Insufficient credits"
                    )

                user.available_credits -= 10
                user.reserved_credits += 10

                job = Job(
                    user_id=user_id,
                    idempotency_key=idempotency_key,
                    status="queued",
                    credit_cost=10
                )
                db.add(job)
                db.flush()
                job_id = job.id

                db.add(CreditTransaction(
                    user_id=user_id,
                    job_id=job_id,
                    action="reserve",
                    amount=10
                ))

    except IntegrityError:
        with SessionLocal() as db:
            existing = db.scalar(
                select(Job).where(
                    Job.user_id == user_id,
                    Job.idempotency_key == idempotency_key
                )
            )
            if existing:
                return {
                    "job_id": existing.id,
                    "status": existing.status
                }
        raise

    if existing_job:
        return existing_job

    try:
        generate_video_task.apply_async(
            args=[job_id],
            task_id=job_id
        )
    except Exception:
        release_job(job_id)
        raise HTTPException(
            status_code=503,
            detail="Queue unavailable; credits released"
        )

    return {"job_id": job_id, "status": "queued"}
app.add_middleware(MetricsMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

app.add_api_route(
    "/metrics",
    metrics_endpoint,
    methods=["GET"],
    include_in_schema=False
)

@app.get("/api/jobs/{job_id}")
def get_job(
    job_id: str,
    user_id: str = Depends(get_current_user)
):
    with SessionLocal() as db:
        job = db.scalar(
            select(Job).where(
                Job.id == job_id,
                Job.user_id == user_id
            )
        )

        if not job:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )

        return {
            "job_id": job.id,
            "status": job.status,
            "result_url": job.result_url
        }

