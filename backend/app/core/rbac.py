from __future__ import annotations

from collections.abc import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import ExpiredSignatureError, InvalidTokenError
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import UserRole
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_session
from app.models.users import User

bearer_scheme = HTTPBearer(
    auto_error=False,
    bearerFormat="JWT",
    description="Masukkan access token JWT hasil login.",
)


class CurrentUser(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    is_active: bool = True


def _extract_bearer_token(
    credentials: HTTPAuthorizationCredentials | None,
) -> str | None:
    if not credentials:
        return None
    return credentials.credentials


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> CurrentUser:
    token = _extract_bearer_token(credentials)
    if not token:
        raise UnauthorizedError("Token autentikasi wajib dikirim.")

    try:
        payload = decode_access_token(token)
    except ExpiredSignatureError as exc:
        raise UnauthorizedError("Token autentikasi sudah kedaluwarsa.") from exc
    except InvalidTokenError as exc:
        raise UnauthorizedError("Token autentikasi tidak valid.") from exc

    subject = payload.get("sub")
    if not subject:
        raise UnauthorizedError("Token autentikasi tidak valid.")

    try:
        user_id = int(str(subject))
    except ValueError as exc:
        raise UnauthorizedError("Token autentikasi tidak valid.") from exc

    user = await session.scalar(select(User).where(User.id == user_id))
    if user is None or not user.is_active:
        raise UnauthorizedError("User tidak ditemukan atau tidak aktif.")

    return CurrentUser(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
    )


async def get_optional_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> CurrentUser | None:
    if not _extract_bearer_token(credentials):
        return None
    return await get_current_user(credentials, session)


def require_roles(*allowed_roles: UserRole) -> Callable[[CurrentUser], CurrentUser]:
    def dependency(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if current_user.role not in allowed_roles:
            raise ForbiddenError("User tidak memiliki izin untuk mengakses resource ini.")
        return current_user

    return dependency
