from __future__ import annotations

from collections.abc import Callable
from uuid import UUID

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr

from app.core.constants import UserRole
from app.core.exceptions import FeatureNotImplementedError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


class CurrentUser(BaseModel):
    id: UUID
    name: str
    email: EmailStr
    role: UserRole
    is_active: bool = True


async def get_current_user(token: str | None = Depends(oauth2_scheme)) -> CurrentUser:
    raise FeatureNotImplementedError(
        "FR-AUTH-006",
        "Resolusi user dari token belum diimplementasikan.",
    )


def require_roles(*allowed_roles: UserRole) -> Callable[[CurrentUser], CurrentUser]:
    def dependency(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if current_user.role not in allowed_roles:
            raise FeatureNotImplementedError(
                "FR-AUTH-003",
                "Pemeriksaan role-based access control belum diimplementasikan penuh.",
            )
        return current_user

    return dependency
