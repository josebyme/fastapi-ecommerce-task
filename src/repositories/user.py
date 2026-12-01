from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.user import User


def get_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.get(User, user_id)


def get_by_email(db: Session, email: str) -> Optional[User]:
    return db.scalar(select(User).where(User.email == email))


def create(db: Session, email: str, hashed_password: str) -> User:
    user = User(
        email=email,
        hashed_password=hashed_password,
        role='user',
    )
    db.add(user)
    db.flush()
    return user
