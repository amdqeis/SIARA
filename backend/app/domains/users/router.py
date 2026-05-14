from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, status

from app.common.placeholders import not_implemented
from app.common.responses import ErrorResponse
from app.domains.users.schemas import UserCreate, UserUpdate

router = APIRouter(responses={status.HTTP_501_NOT_IMPLEMENTED: {"model": ErrorResponse}})


@router.get("/admin/users", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def list_users() -> None:
    not_implemented("FR-USER-001")


@router.post("/admin/users", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def create_user(payload: UserCreate) -> None:
    not_implemented("FR-USER-002")


@router.get("/admin/users/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def get_user(id: UUID) -> None:
    not_implemented("FR-USER-001")


@router.put("/admin/users/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def update_user(id: UUID, payload: UserUpdate) -> None:
    not_implemented("FR-USER-003")


@router.delete("/admin/users/{id}", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def delete_user(id: UUID) -> None:
    not_implemented("FR-USER-005")
