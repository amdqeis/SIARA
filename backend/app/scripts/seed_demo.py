from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any

from sqlalchemy import func, select

from app.core.config import get_settings
from app.core.exceptions import BadRequestError
from app.core.security import hash_password
from app.db import import_models as _import_models  # noqa: F401
from app.db.base import Base
from app.db.session import _get_engine, _get_session_factory
from app.models.academic_years import AcademicYear
from app.models.audit_logs import AuditLog
from app.models.chat import ChatMessage, ChatSession
from app.models.chat_limits import ChatLimit
from app.models.class_migrations import ClassMigration
from app.models.classes import SchoolClass
from app.models.exports import ExportLog
from app.models.moderation_violations import ModerationViolation
from app.models.module_processing import ModuleChunk
from app.models.modules import LearningModule
from app.models.students import Student
from app.models.subjects import ClassSubject, Subject
from app.models.teachers import Teacher
from app.models.teaching_assignments import TeachingAssignment
from app.models.users import User
from app.scripts import seed_data

DEMO_CREDENTIALS = seed_data.DEMO_CREDENTIALS
build_seed_blueprint = seed_data.build_seed_blueprint

SeedBlueprint = dict[str, list[dict[str, Any]]]
SeedStep = Callable[[Any, SeedBlueprint], Awaitable[None]]
__all__ = ("DEMO_CREDENTIALS", "build_seed_blueprint", "seed_demo", "main")


def _ensure_non_production_seed() -> None:
    settings = get_settings()
    if settings.app_env.lower() in {"prod", "production"}:
        raise BadRequestError("Seed demo hard reset ditolak pada environment production.")


def _build_seed_pdf_bytes(title: str, description: str | None = None) -> bytes:
    lines = [title.strip()]
    if description:
        lines.append(description.strip())
    text = " - ".join(line for line in lines if line)
    pdf_body = f"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 200] /Contents 4 0 R >>
endobj
4 0 obj
<< /Length 72 >>
stream
BT
/F1 12 Tf
50 140 Td
({text}) Tj
ET
endstream
endobj
xref
0 5
0000000000 65535 f 
0000000010 00000 n 
0000000063 00000 n 
0000000122 00000 n 
0000000200 00000 n 
trailer
<< /Root 1 0 R /Size 5 >>
startxref
310
%%EOF
"""
    return pdf_body.encode("utf-8")


def _ensure_seed_module_files(blueprint: SeedBlueprint) -> None:
    settings = get_settings()
    storage_root = getattr(settings, "storage_absolute_dir", Path.cwd() / "storage")
    for row in blueprint.get("modules", []):
        relative_path = Path(row["file_path"])
        absolute_path = storage_root / relative_path
        absolute_path.parent.mkdir(parents=True, exist_ok=True)
        absolute_path.write_bytes(_build_seed_pdf_bytes(row["title"], row.get("description")))


def _clear_demo_modules(blueprint: SeedBlueprint) -> SeedBlueprint:
    demo_blueprint = dict(blueprint)
    demo_blueprint["modules"] = []
    demo_blueprint["module_chunks"] = []
    return demo_blueprint


async def synchronize_primary_key_sequences(session) -> None:
    for table in Base.metadata.sorted_tables:
        id_column = table.c.get("id")
        if id_column is None or not id_column.primary_key:
            continue

        table_name = f"{table.schema}.{table.name}" if table.schema else table.name
        sequence_name = await session.scalar(select(func.pg_get_serial_sequence(table_name, "id")))
        if not sequence_name:
            continue

        max_id = await session.scalar(select(func.max(id_column)))
        if max_id is None:
            await session.execute(select(func.setval(sequence_name, 1, False)))
            continue

        await session.execute(select(func.setval(sequence_name, max_id, True)))


async def reset_database() -> None:
    engine = _get_engine()

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)


async def seed_users_and_profiles(session, blueprint: SeedBlueprint) -> None:
    session.add_all(
        [
            User(
                id=row["id"],
                name=row["name"],
                email=row["email"],
                password_hash=hash_password(row["password"]),
                role=row["role"],
                is_active=row["is_active"],
            )
            for row in blueprint["users"]
        ]
    )
    await session.flush()

    session.add_all([Teacher(**row) for row in blueprint["teachers"]])
    await session.flush()


async def seed_academic_structure(session, blueprint: SeedBlueprint) -> None:
    session.add_all([AcademicYear(**row) for row in blueprint["academic_years"]])
    await session.flush()

    session.add_all([Subject(**row) for row in blueprint["subjects"]])
    await session.flush()

    session.add_all([SchoolClass(**row) for row in blueprint["classes"]])
    await session.flush()

    session.add_all([ClassSubject(**row) for row in blueprint["class_subjects"]])
    await session.flush()

    session.add_all([TeachingAssignment(**row) for row in blueprint["teaching_assignments"]])
    await session.flush()


async def seed_learning_content(session, blueprint: SeedBlueprint) -> None:
    session.add_all([LearningModule(**row) for row in blueprint["modules"]])
    await session.flush()

    session.add_all([ModuleChunk(**row) for row in blueprint["module_chunks"]])
    await session.flush()


async def seed_student_activity(session, blueprint: SeedBlueprint) -> None:
    session.add_all([Student(**row) for row in blueprint["students"]])
    await session.flush()

    session.add_all([ChatSession(**row) for row in blueprint["chat_sessions"]])
    await session.flush()

    session.add_all([ChatMessage(**row) for row in blueprint["chat_messages"]])
    await session.flush()

    session.add_all([ChatLimit(**row) for row in blueprint["chat_limits"]])
    await session.flush()

    session.add_all([ClassMigration(**row) for row in blueprint["class_migrations"]])
    await session.flush()


async def seed_operational_logs(session, blueprint: SeedBlueprint) -> None:
    session.add_all([AuditLog(**row) for row in blueprint["audit_logs"]])
    await session.flush()

    session.add_all([ExportLog(**row) for row in blueprint["export_logs"]])
    await session.flush()

    session.add_all([ModerationViolation(**row) for row in blueprint["moderation_violations"]])
    await session.flush()


SEED_STEPS: tuple[SeedStep, ...] = (
    seed_users_and_profiles,
    seed_academic_structure,
    seed_learning_content,
    seed_student_activity,
    seed_operational_logs,
)


async def seed_demo() -> None:
    _ensure_non_production_seed()
    blueprint = _clear_demo_modules(build_seed_blueprint())
    _ensure_seed_module_files(blueprint)

    await reset_database()

    async with _get_session_factory()() as session:
        for step in SEED_STEPS:
            await step(session, blueprint)
        await synchronize_primary_key_sequences(session)
        await session.commit()


def main() -> None:
    asyncio.run(seed_demo())


if __name__ == "__main__":
    main()
