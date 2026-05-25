from __future__ import annotations

from collections.abc import AsyncGenerator
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings


def _normalize_database_url(url: str) -> str:
    """Ensure the URL uses the asyncpg driver required by the async engine."""
    for sync_prefix in ("postgresql+psycopg2://", "postgresql://"):
        if url.startswith(sync_prefix):
            return url.replace(sync_prefix, "postgresql+asyncpg://", 1)
    return url


@lru_cache
def _get_engine():
    settings = get_settings()
    return create_async_engine(
        _normalize_database_url(settings.database_url),
        echo=settings.debug,
        pool_pre_ping=True,
    )


@lru_cache
def _get_session_factory():
    return async_sessionmaker(
        bind=_get_engine(),
        expire_on_commit=False,
        autoflush=False,
    )


def get_session_factory():
    return _get_session_factory()


async def get_session() -> AsyncGenerator[AsyncSession]:
    factory = _get_session_factory()
    async with factory() as session:
        yield session
