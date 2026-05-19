from __future__ import annotations

import asyncio

from sqlalchemy import select

from app.core.config import get_settings
from app.core.constants import UserRole
from app.core.exceptions import BadRequestError
from app.core.security import hash_password
<<<<<<< HEAD
from app.db.session import _get_session_factory
=======
from app.db import import_models as _import_models  # noqa: F401
from app.db.session import AsyncSessionLocal
>>>>>>> 5e8b581110e87de99fa9cdc72b6c01199b7fb2d6
from app.models.users import User


async def seed_admin() -> None:
    settings = get_settings()
    if not settings.admin_email or not settings.admin_password:
        raise BadRequestError("ADMIN_EMAIL dan ADMIN_PASSWORD wajib diset untuk seed admin.")

    async with _get_session_factory()() as session:
        existing = await session.scalar(
            select(User).where(User.email == settings.admin_email.lower())
        )
        if existing is None:
            session.add(
                User(
                    name=settings.admin_name,
                    email=settings.admin_email.lower(),
                    password_hash=hash_password(settings.admin_password),
                    role=UserRole.ADMIN,
                    is_active=True,
                )
            )
        else:
            existing.name = settings.admin_name
            existing.password_hash = hash_password(settings.admin_password)
            existing.role = UserRole.ADMIN
            existing.is_active = True
        await session.commit()


def main() -> None:
    asyncio.run(seed_admin())


if __name__ == "__main__":
    main()
