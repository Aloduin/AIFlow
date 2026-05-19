from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import CurrentUser
from app.models.user import User


def build_user_from_current_user(current: CurrentUser) -> User:
    now = datetime.now(UTC)
    return User(
        username=current.username,
        email=current.email,
        display_name=current.username,
        created_at=now,
        updated_at=now,
    )


def upsert_user_from_current_user(db: Session, current: CurrentUser) -> User:
    existing = db.scalar(select(User).where(User.username == current.username))
    now = datetime.now(UTC)
    if existing:
        existing.email = current.email
        existing.updated_at = now
        db.commit()
        db.refresh(existing)
        return existing

    user = build_user_from_current_user(current)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
