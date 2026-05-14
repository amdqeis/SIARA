from __future__ import annotations

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.auth.schemas import LoginRequest

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.post("/login", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def login(payload: LoginRequest) -> None:
    not_implemented("FR-AUTH-001")


@router.post("/logout", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def logout() -> None:
    not_implemented("FR-AUTH-005")


@router.get("/me", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def me() -> None:
    not_implemented("FR-AUTH-006")
