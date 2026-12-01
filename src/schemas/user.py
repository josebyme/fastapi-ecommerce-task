from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)


class UserCredentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator('password')
    @classmethod
    def validate_password_bytes(cls, password: str) -> str:
        if len(password.encode('utf-8')) > 72:
            raise ValueError('La contraseña no puede superar 72 bytes')
        return password


class UserCreate(UserCredentials):
    pass


class UserLogin(UserCredentials):
    pass


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: Literal['user', 'admin']
    created_at: datetime


class TokenRead(BaseModel):
    access_token: str
    token_type: str
