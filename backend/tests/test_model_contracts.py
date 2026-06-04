from __future__ import annotations

from app.db import import_models as _import_models  # noqa: F401
from app.db.base import Base
from app.models.chat import ChatMessage
from app.models.exports import ExportLog
from app.models.module_processing import ModuleChunk
from app.models.modules import LearningModule
from app.models.users import User


def test_model_columns_match_srs_table_contracts() -> None:
    expected_columns = {
        "academic_years": {
            "id",
            "name",
            "start_date",
            "end_date",
            "is_active",
            "created_at",
            "updated_at",
        },
        "audit_logs": {
            "id",
            "user_id",
            "action",
            "target_type",
            "target_id",
            "description",
            "created_at",
        },
        "chat_limits": {
            "id",
            "student_id",
            "date",
            "limit_count",
            "used_count",
            "created_at",
            "updated_at",
        },
        "chat_messages": {
            "id",
            "chat_session_id",
            "sender_type",
            "message",
            "token_used",
            "created_at",
        },
        "chat_sessions": {
            "id",
            "student_id",
            "class_id",
            "subject_id",
            "academic_year_id",
            "title",
            "created_at",
            "updated_at",
        },
        "class_migrations": {
            "id",
            "student_id",
            "from_class_id",
            "to_class_id",
            "academic_year_id",
            "migrated_by_admin_id",
            "reason",
            "created_at",
        },
        "class_subjects": {
            "id",
            "class_id",
            "subject_id",
            "created_at",
            "updated_at",
            "deleted_at",
        },
        "classes": {
            "id",
            "name",
            "grade_level",
            "homeroom_teacher_id",
            "academic_year_id",
            "created_at",
            "updated_at",
            "deleted_at",
        },
        "export_logs": {
            "id",
            "user_id",
            "export_type",
            "filter_payload",
            "file_url",
            "created_at",
        },
        "module_chunks": {
            "id",
            "module_id",
            "content",
            "page_number",
            "embedding_id",
            "embedding_values",
            "embedding_vector",
            "created_at",
        },
        "modules": {
            "id",
            "teacher_id",
            "subject_id",
            "class_id",
            "title",
            "description",
            "file_path",
            "original_filename",
            "stored_filename",
            "file_size",
            "mime_type",
            "rejection_reason",
            "status",
            "processing_status",
            "processing_error",
            "processed_at",
            "chunk_count",
            "created_at",
            "updated_at",
            "deleted_at",
        },
        "moderation_violations": {
            "id",
            "user_id",
            "question",
            "violation_type",
            "reason",
            "path",
            "created_at",
        },
        "students": {
            "id",
            "user_id",
            "nis",
            "class_id",
            "gender",
            "date_of_birth",
            "phone",
            "address",
            "created_at",
            "updated_at",
            "deleted_at",
        },
        "subjects": {
            "id",
            "name",
            "code",
            "description",
            "created_at",
            "updated_at",
            "deleted_at",
        },
        "teachers": {
            "id",
            "user_id",
            "nip",
            "phone",
            "address",
            "created_at",
            "updated_at",
            "deleted_at",
        },
        "teaching_assignments": {
            "id",
            "teacher_id",
            "class_id",
            "subject_id",
            "academic_year_id",
            "created_at",
            "updated_at",
            "deleted_at",
        },
        "revoked_tokens": {
            "id",
            "created_at",
            "token_jti",
            "user_id",
            "expires_at",
        },
        "users": {
            "id",
            "name",
            "email",
            "password_hash",
            "role",
            "is_active",
            "created_at",
            "updated_at",
        },
    }

    actual_columns = {
        table_name: set(table.columns.keys()) for table_name, table in Base.metadata.tables.items()
    }

    assert actual_columns == expected_columns


def test_model_constraints_cover_core_integrity_cases() -> None:
    chat_limits = Base.metadata.tables["chat_limits"]
    class_subjects = Base.metadata.tables["class_subjects"]
    teaching_assignments = Base.metadata.tables["teaching_assignments"]

    assert "uq_chat_limit_student_date" in {
        constraint.name for constraint in chat_limits.constraints if constraint.name
    }
    assert "uq_class_subject" in {
        constraint.name for constraint in class_subjects.constraints if constraint.name
    }
    assert "uq_teaching_assignment_scope" in {
        constraint.name for constraint in teaching_assignments.constraints if constraint.name
    }


def test_model_indexes_cover_core_lookup_paths() -> None:
    table_names = set(Base.metadata.tables)

    assert "users" in table_names
    assert "chat_sessions" in table_names
    assert "audit_logs" in table_names

    expected_indexes = {
        "users": {"ix_users_email"},
        "students": {"ix_students_nis", "ix_students_class_id"},
        "teachers": {"ix_teachers_nip"},
        "revoked_tokens": {
            "ix_revoked_tokens_token_jti",
            "ix_revoked_tokens_user_id",
            "ix_revoked_tokens_expires_at",
        },
        "chat_sessions": {
            "ix_chat_sessions_student_id",
            "ix_chat_sessions_class_id",
            "ix_chat_sessions_subject_id",
            "ix_chat_sessions_academic_year_id",
        },
        "audit_logs": {
            "ix_audit_logs_user_id",
            "ix_audit_logs_action",
            "ix_audit_logs_target_type",
            "ix_audit_logs_target_id",
        },
        "modules": {
            "ix_modules_processing_status",
        },
        "subjects": {
            "ix_subjects_name",
            "ix_subjects_code",
        },
    }

    for table_name, index_names in expected_indexes.items():
        actual_index_names = {index.name for index in Base.metadata.tables[table_name].indexes}
        assert index_names.issubset(actual_index_names)


def test_sqlalchemy_enums_store_lowercase_values_for_postgresql() -> None:
    assert list(LearningModule.__table__.c.status.type.enums) == [
        "published",
        "archived",
    ]
    assert list(User.__table__.c.role.type.enums) == ["admin", "teacher", "student"]
    assert list(ChatMessage.__table__.c.sender_type.type.enums) == ["student", "ai", "system"]
    assert list(ExportLog.__table__.c.export_type.type.enums) == ["chat_history_pdf"]


def test_module_status_server_default_matches_lowercase_enum_label() -> None:
    server_default = LearningModule.__table__.c.status.server_default

    assert server_default is not None
    assert str(server_default.arg) == "published"


def test_module_chunk_uses_native_vector_column_for_retrieval() -> None:
    assert ModuleChunk.__table__.c.embedding_vector.type.dim == 768


def test_primary_and_module_foreign_keys_use_integer_ids() -> None:
    assert LearningModule.__table__.c.id.type.python_type is int
    assert LearningModule.__table__.c.teacher_id.type.python_type is int
    assert LearningModule.__table__.c.subject_id.type.python_type is int
    assert LearningModule.__table__.c.class_id.type.python_type is int
