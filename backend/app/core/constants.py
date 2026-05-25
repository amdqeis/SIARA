from __future__ import annotations

from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"


class ModuleStatus(StrEnum):
    PUBLISHED = "published"
    ARCHIVED = "archived"


class ModuleProcessingStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"


class MessageSenderType(StrEnum):
    STUDENT = "student"
    AI = "ai"
    SYSTEM = "system"


class ExportType(StrEnum):
    CHAT_HISTORY_PDF = "chat_history_pdf"


class MigrationMode(StrEnum):
    ALL = "all"
    SELECTED = "selected"
    EXCLUDE = "exclude"
