from __future__ import annotations

from app.db import import_models as _import_models  # noqa: F401
from app.db.base import Base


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
        },
        "classes": {
            "id",
            "name",
            "grade_level",
            "homeroom_teacher_id",
            "academic_year_id",
            "created_at",
            "updated_at",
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
            "created_at",
        },
        "modules": {
            "id",
            "teacher_id",
            "subject_id",
            "class_id",
            "title",
            "description",
            "file_url",
            "file_type",
            "rejection_reason",
            "status",
            "created_at",
            "updated_at",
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
        },
        "subjects": {
            "id",
            "name",
            "description",
            "created_at",
            "updated_at",
        },
        "teachers": {
            "id",
            "user_id",
            "nip",
            "phone",
            "address",
            "created_at",
            "updated_at",
        },
        "teaching_assignments": {
            "id",
            "teacher_id",
            "class_id",
            "subject_id",
            "academic_year_id",
            "created_at",
            "updated_at",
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
    }

    for table_name, index_names in expected_indexes.items():
        actual_index_names = {index.name for index in Base.metadata.tables[table_name].indexes}
        assert index_names.issubset(actual_index_names)
