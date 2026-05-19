from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.responses import ErrorResponse, SuccessResponse
from app.core.rbac import CurrentUser, get_current_user
from app.db.session import get_session
from app.repositories.auth import AuthRepository
from app.schemas.auth import AuthenticatedUser, LoginRequest, TokenResponse
from app.services.auth import AuthService

router = APIRouter(responses={status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse}})


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest, session: AsyncSession = Depends(get_session)
) -> TokenResponse:
    service = AuthService(AuthRepository(session))
    return await service.login(payload.email, payload.password)


@router.post("/logout", response_model=SuccessResponse)
async def logout() -> SuccessResponse:
    return SuccessResponse(data={"message": "Logout berhasil. Hapus token di client."})


@router.get("/me", response_model=AuthenticatedUser)
async def me(current_user: CurrentUser = Depends(get_current_user)) -> AuthenticatedUser:
    return AuthenticatedUser(**current_user.model_dump())
