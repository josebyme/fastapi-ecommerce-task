import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

import src.repositories.user as users_repo
from src.core.config import settings
from src.db.session import get_db
from src.models.user import User


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Se requiere un token Bearer',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            options={'require': ['sub', 'exp']},
        )
        subject = payload.get('sub')

        if not isinstance(subject, str):
            raise ValueError('El subject del token no es válido')

        user_id = int(subject)
    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='El token no es válido o ha expirado',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    user = users_repo.get_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='El usuario del token no existe',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    return user


def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Se requiere el rol de administrador',
        )

    return current_user
