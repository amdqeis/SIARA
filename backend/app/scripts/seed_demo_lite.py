from __future__ import annotations

import asyncio
from typing import Any

from app.db.session import _get_session_factory
from app.scripts.seed_data import build_seed_blueprint as build_full_seed_blueprint
from app.scripts.seed_demo import (
    _ensure_non_production_seed,
    reset_database,
    seed_academic_structure,
    seed_student_activity,
    seed_users_and_profiles,
    synchronize_primary_key_sequences,
)

SeedBlueprint = dict[str, list[dict[str, Any]]]
__all__ = ("build_lite_seed_blueprint", "seed_demo_lite", "main")


def build_lite_seed_blueprint() -> SeedBlueprint:
    blueprint = build_full_seed_blueprint()

    teachers = [row.copy() for row in blueprint["teachers"]]
    students = [row.copy() for row in blueprint["students"]]

    teacher_user_ids = {row["user_id"] for row in teachers}
    student_user_ids = {row["user_id"] for row in students}
    user_ids = teacher_user_ids | student_user_ids
    user_ids.update(
        row["id"]
        for row in blueprint["users"]
        if getattr(row["role"], "value", row["role"]) == "admin"
    )

    classes = [row.copy() for row in blueprint["classes"]]
    academic_year_ids = {row["academic_year_id"] for row in classes}
    academic_years = [
        row.copy()
        for row in blueprint["academic_years"]
        if row["id"] in academic_year_ids
    ]
    users = [row.copy() for row in blueprint["users"] if row["id"] in user_ids]

    return {
        "academic_years": academic_years,
        "subjects": [],
        "users": users,
        "teachers": teachers,
        "classes": classes,
        "class_subjects": [],
        "teaching_assignments": [],
        "students": students,
        "modules": [],
        "module_chunks": [],
        "chat_sessions": [],
        "chat_messages": [],
        "chat_limits": [],
        "class_migrations": [],
        "audit_logs": [],
        "export_logs": [],
        "moderation_violations": [],
    }


async def seed_demo_lite() -> None:
    _ensure_non_production_seed()
    blueprint = build_lite_seed_blueprint()

    await reset_database()

    async with _get_session_factory()() as session:
        await seed_users_and_profiles(session, blueprint)
        await seed_academic_structure(session, blueprint)
        await seed_student_activity(session, blueprint)
        await synchronize_primary_key_sequences(session)
        await session.commit()


def main() -> None:
    asyncio.run(seed_demo_lite())


if __name__ == "__main__":
    main()
