from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import inspect

import app.models.academic_years  # noqa: F401
import app.models.chat  # noqa: F401
import app.models.classes  # noqa: F401
from app.api.routes.auth import router as auth_router
from app.db import import_models as _import_models  # noqa: F401
from app.db.base import Base
from app.main import app
from app.models.chat import ChatMessage, ChatSession
from app.models.class_migrations import ClassMigration
from app.models.classes import SchoolClass
from app.models.module_processing import ModuleChunk
from app.models.modules import LearningModule
from app.models.teachers import Teacher
from app.repositories.auth import AuthRepository
from app.schemas.auth import LoginRequest
from app.services.auth import AuthService


@pytest.mark.anyio
async def test_root_health() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.anyio
async def test_api_health() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.anyio
async def test_openapi_contains_srs_routes() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    paths = schema["paths"]
    security_schemes = schema["components"]["securitySchemes"]
    assert "/api/auth/login" in paths
    assert "/api/admin/teachers" in paths
    assert "/api/student/chat-sessions/{id}/messages" in paths
    assert "/api/exports/chat-history/pdf" in paths
    assert "/api/v1/auth/login" not in paths
    assert "/api/notifications" not in paths
    assert "/api/admin/modules/{id}/approve" not in paths
    assert "/api/admin/modules/{id}/reject" not in paths
    assert security_schemes["HTTPBearer"]["type"] == "http"
    assert security_schemes["HTTPBearer"]["scheme"] == "bearer"
    assert security_schemes["HTTPBearer"]["bearerFormat"] == "JWT"
    assert "OAuth2PasswordBearer" not in security_schemes


@pytest.mark.anyio
async def test_moderation_endpoint_returns_standard_success() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/moderation/check", json={"question": "Halo"})

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["allowed"] is True


def test_refactored_modules_import_cleanly() -> None:
    assert auth_router.routes
    assert SchoolClass.__module__ == "app.models.classes"
    assert LoginRequest.__module__ == "app.schemas.auth"
    assert AuthRepository.__module__ == "app.repositories.auth"
    assert AuthService.__module__ == "app.services.auth"


def test_metadata_registers_all_expected_tables() -> None:
    expected_tables = {
        "academic_years",
        "audit_logs",
        "chat_limits",
        "chat_messages",
        "chat_sessions",
        "class_migrations",
        "class_subjects",
        "classes",
        "export_logs",
        "module_chunks",
        "modules",
        "revoked_tokens",
        "students",
        "subjects",
        "teachers",
        "teaching_assignments",
        "users",
    }

    assert expected_tables.issubset(Base.metadata.tables)


def test_relationships_are_configured() -> None:
    school_class_relationships = inspect(SchoolClass).relationships
    teacher_relationships = inspect(Teacher).relationships
    class_migration_relationships = inspect(ClassMigration).relationships
    chat_session_relationships = inspect(ChatSession).relationships
    learning_module_relationships = inspect(LearningModule).relationships
    chat_message_relationships = inspect(ChatMessage).relationships
    module_chunk_relationships = inspect(ModuleChunk).relationships

    assert school_class_relationships["homeroom_teacher"].mapper.class_ is Teacher
    assert teacher_relationships["homeroom_of_classes"].mapper.class_ is SchoolClass
    assert class_migration_relationships["from_class"].mapper.class_ is SchoolClass
    assert class_migration_relationships["to_class"].mapper.class_ is SchoolClass
    assert chat_session_relationships["messages"].mapper.class_ is ChatMessage
    assert learning_module_relationships["chunks"].mapper.class_ is ModuleChunk
    assert chat_message_relationships["chat_session"].mapper.class_ is ChatSession
    assert module_chunk_relationships["module"].mapper.class_ is LearningModule
    assert "delete-orphan" in chat_session_relationships["messages"].cascade
    assert "delete-orphan" in learning_module_relationships["chunks"].cascade
