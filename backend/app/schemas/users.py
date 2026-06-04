from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from app.core.constants import UserRole


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: UserRole


class UserUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    password: str | None = None
    role: UserRole | None = None
    is_active: bool | None = None


class UserRead(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    is_active: bool


class BulkDeleteUsersRequest(BaseModel):
    role: Literal["teacher", "student"]
    ids: list[int] = Field(min_length=1)
