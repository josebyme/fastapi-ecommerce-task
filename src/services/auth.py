from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

import src.repositories.user as users_repo
from src.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from src.models.user import User
from src.schemas.user import UserCreate, UserLogin


def register_user(db: Session, payload: UserCreate) -> User:
    email = str(payload.email)

    if users_repo.get_by_email(db, email) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Ya existe una cuenta con ese correo',
        )

    try:
        user = users_repo.create(
            db,
            email=email,
            hashed_password=hash_password(payload.password),
        )
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Ya existe una cuenta con ese correo',
        ) from error
    except SQLAlchemyError:
        db.rollback()
        raise


def login_user(db: Session, payload: UserLogin) -> dict[str, str]:
    user = users_repo.get_by_email(db, str(payload.email))

    if user is None or not verify_password(
        payload.password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Correo o contraseña incorrectos',
        )

    return {
        'access_token': create_access_token(str(user.id)),
        'token_type': 'bearer',
    }
