from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, EmailStr


class TeacherCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    nip: str
    phone: str | None = None
    address: str | None = None


class TeacherUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    password: str | None = None
    nip: str | None = None
    phone: str | None = None
    address: str | None = None
    is_active: bool | None = None


class TeacherRead(BaseModel):
    id: UUID
    user_id: UUID
    nip: str
    phone: str | None = None
    address: str | None = None
