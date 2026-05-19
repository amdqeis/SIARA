from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import BaseModel, EmailStr


class StudentCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    nis: str
    class_id: UUID
    gender: str | None = None
    date_of_birth: date | None = None
    phone: str | None = None
    address: str | None = None


class StudentUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    password: str | None = None
    nis: str | None = None
    class_id: UUID | None = None
    gender: str | None = None
    date_of_birth: date | None = None
    phone: str | None = None
    address: str | None = None
    is_active: bool | None = None


class StudentImportRequest(BaseModel):
    dry_run: bool = False


class StudentRead(BaseModel):
    id: UUID
    user_id: UUID
    nis: str
    class_id: UUID
