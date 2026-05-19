from __future__ import annotations

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.services.mvp import MvpService


def get_mvp_service(session: AsyncSession = Depends(get_session)) -> MvpService:
    return MvpService(session)
