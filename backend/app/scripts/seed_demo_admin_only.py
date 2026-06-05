from __future__ import annotations

import asyncio
from typing import Any

from app.db.session import _get_session_factory
from app.scripts.seed_data import build_seed_blueprint as build_full_seed_blueprint
from app.scripts.seed_demo import (
    _ensure_non_production_seed,
    reset_database,
    seed_users_and_profiles,
    synchronize_primary_key_sequences,
)

SeedBlueprint = dict[str, list[dict[str, Any]]]
__all__ = ("build_empty_seed_blueprint", "seed_demo_empty", "main")


def build_empty_seed_blueprint() -> SeedBlueprint:
    # Ambil blueprint bawaan untuk mengekstrak data admin
    blueprint = build_full_seed_blueprint()

    # Cari semua user yang memiliki role admin
    admin_users = [
        row.copy()
        for row in blueprint["users"]
        if getattr(row["role"], "value", row["role"]) == "admin"
    ]

    # Pastikan HANYA ADA 1 akun admin yang dimasukkan (ambil index pertama jika ada)
    single_admin = [admin_users[0]] if admin_users else []

    # Kembalikan blueprint yang sepenuhnya kosong kecuali untuk 1 admin tadi
    return {
        "academic_years": [],
        "subjects": [],
        "users": single_admin,
        "teachers": [],
        "classes": [],
        "class_subjects": [],
        "teaching_assignments": [],
        "students": [],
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


async def seed_demo_empty() -> None:
    # Selalu pastikan perlindungan agar tidak menghapus database production!
    _ensure_non_production_seed()
    blueprint = build_empty_seed_blueprint()

    # Reset (Drop & Recreate) seluruh tabel database
    await reset_database()

    async with _get_session_factory()() as session:
        # Kita hanya perlu menjalankan seed untuk users (teachers otomatis di-skip karena list-nya kosong)
        await seed_users_and_profiles(session, blueprint)
        
        # Sinkronisasi sequence primary key setelah insert
        await synchronize_primary_key_sequences(session)
        await session.commit()


def main() -> None:
    asyncio.run(seed_demo_empty())


if __name__ == "__main__":
    main()