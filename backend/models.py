
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    String, Integer, DateTime, ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


def now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    username: Mapped[str] = mapped_column(
        String(100), unique=True
    )
    password_hash: Mapped[str] = mapped_column(String(300))
    available_credits: Mapped[int] = mapped_column(
        Integer, default=100
    )
    reserved_credits: Mapped[int] = mapped_column(
        Integer, default=0
    )


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id"), index=True
    )
    idempotency_key: Mapped[str] = mapped_column(String(128))
    status: Mapped[str] = mapped_column(
        String(20), default="queued"
    )
    credit_cost: Mapped[int] = mapped_column(
        Integer, default=10
    )
    result_url: Mapped[str | None] = mapped_column(
        String(300), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=now,
        onupdate=now
    )
    attempts: Mapped[int] = mapped_column(
    Integer, default=0, nullable=False
   )

    lease_token: Mapped[str | None] = mapped_column(
    String(36), nullable=True
   )

    lease_expires_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True), nullable=True
   )

    __table_args__ = (
        UniqueConstraint(
            "user_id", "idempotency_key",
            name="uq_user_idempotency"
        ),
    )


class CreditTransaction(Base):
    __tablename__ = "credit_transactions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id")
    )
    job_id: Mapped[str] = mapped_column(
        ForeignKey("jobs.id")
    )
    action: Mapped[str] = mapped_column(String(20))
    amount: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=now
    )

    __table_args__ = (
        UniqueConstraint(
            "job_id", "action",
            name="uq_job_action"
        ),
    )
