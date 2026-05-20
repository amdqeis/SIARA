from __future__ import annotations

from app.core.constants import ExportType, MessageSenderType, ModuleStatus, UserRole
from app.core.security import hash_password, verify_password
from app.scripts.seed_demo import DEMO_CREDENTIALS, build_seed_blueprint


def test_seed_blueprint_covers_expected_record_counts() -> None:
    blueprint = build_seed_blueprint()

    assert len(blueprint["academic_years"]) == 2
    assert len(blueprint["users"]) == 10
    assert len(blueprint["teachers"]) == 4
    assert len(blueprint["classes"]) == 4
    assert len(blueprint["subjects"]) == 3
    assert len(blueprint["class_subjects"]) == 9
    assert len(blueprint["teaching_assignments"]) == 7
    assert len(blueprint["students"]) == 5
    assert len(blueprint["modules"]) == 4
    assert len(blueprint["module_chunks"]) == 6
    assert len(blueprint["chat_sessions"]) == 4
    assert len(blueprint["chat_messages"]) == 10
    assert len(blueprint["chat_limits"]) == 2
    assert len(blueprint["class_migrations"]) == 1
    assert len(blueprint["audit_logs"]) == 4
    assert len(blueprint["export_logs"]) == 2
    assert len(blueprint["moderation_violations"]) == 1


def test_seed_blueprint_relations_and_constraints_are_coherent() -> None:
    blueprint = build_seed_blueprint()

    academic_year_ids = {row["id"] for row in blueprint["academic_years"]}
    subject_ids = {row["id"] for row in blueprint["subjects"]}
    user_ids = {row["id"] for row in blueprint["users"]}
    teacher_ids = {row["id"] for row in blueprint["teachers"]}
    class_ids = {row["id"] for row in blueprint["classes"]}
    student_ids = {row["id"] for row in blueprint["students"]}
    module_ids = {row["id"] for row in blueprint["modules"]}
    assignment_scope = {
        (row["class_id"], row["subject_id"]) for row in blueprint["class_subjects"]
    }

    assert sum(row["is_active"] for row in blueprint["academic_years"]) == 1
    assert {row["role"] for row in blueprint["users"]} == {
        UserRole.ADMIN,
        UserRole.TEACHER,
        UserRole.STUDENT,
    }

    assert all(row["user_id"] in user_ids for row in blueprint["teachers"])
    assert all(row["academic_year_id"] in academic_year_ids for row in blueprint["classes"])
    assert all(row["homeroom_teacher_id"] in teacher_ids for row in blueprint["classes"])

    for row in blueprint["class_subjects"]:
        assert row["class_id"] in class_ids
        assert row["subject_id"] in subject_ids

    for row in blueprint["teaching_assignments"]:
        assert row["teacher_id"] in teacher_ids
        assert row["class_id"] in class_ids
        assert row["subject_id"] in subject_ids
        assert row["academic_year_id"] in academic_year_ids
        assert (row["class_id"], row["subject_id"]) in assignment_scope

    for row in blueprint["students"]:
        assert row["user_id"] in user_ids
        assert row["class_id"] in class_ids

    for row in blueprint["modules"]:
        assert row["teacher_id"] in teacher_ids
        assert row["class_id"] in class_ids
        assert row["subject_id"] in subject_ids
        assert row["status"] in {ModuleStatus.PUBLISHED, ModuleStatus.ARCHIVED}
        assert (row["teacher_id"], row["class_id"], row["subject_id"]) in {
            (assignment["teacher_id"], assignment["class_id"], assignment["subject_id"])
            for assignment in blueprint["teaching_assignments"]
        }

    for row in blueprint["module_chunks"]:
        assert row["module_id"] in module_ids
        assert isinstance(row["embedding_values"], list)
        assert row["embedding_values"]

    for row in blueprint["chat_sessions"]:
        assert row["student_id"] in student_ids
        assert row["class_id"] in class_ids
        assert row["subject_id"] in subject_ids
        assert row["academic_year_id"] in academic_year_ids

    chat_session_ids = {row["id"] for row in blueprint["chat_sessions"]}
    for row in blueprint["chat_messages"]:
        assert row["chat_session_id"] in chat_session_ids
        assert row["sender_type"] in {MessageSenderType.STUDENT, MessageSenderType.AI}

    for row in blueprint["chat_limits"]:
        assert row["student_id"] in student_ids
        assert row["used_count"] <= row["limit_count"]

    migration = blueprint["class_migrations"][0]
    assert migration["student_id"] in student_ids
    assert migration["from_class_id"] in class_ids
    assert migration["to_class_id"] in class_ids
    assert migration["from_class_id"] != migration["to_class_id"]
    assert migration["migrated_by_admin_id"] in user_ids

    assert all(row["user_id"] in user_ids for row in blueprint["audit_logs"])
    assert all(row["user_id"] in user_ids for row in blueprint["export_logs"])
    assert all(row["export_type"] is ExportType.CHAT_HISTORY_PDF for row in blueprint["export_logs"])
    assert blueprint["moderation_violations"][0]["user_id"] in user_ids


def test_seed_demo_credentials_are_deterministic_and_hashable() -> None:
    blueprint = build_seed_blueprint()
    users_by_email = {row["email"]: row for row in blueprint["users"]}

    assert users_by_email[DEMO_CREDENTIALS["admin"]["email"]]["role"] is UserRole.ADMIN
    assert users_by_email[DEMO_CREDENTIALS["student_7a"]["email"]]["role"] is UserRole.STUDENT

    for credentials in DEMO_CREDENTIALS.values():
        hashed = hash_password(credentials["password"])
        assert verify_password(credentials["password"], hashed) is True


def test_seed_blueprint_uses_non_versioned_api_paths() -> None:
    blueprint = build_seed_blueprint()

    assert blueprint["moderation_violations"][0]["path"] == "/api/moderation/check"
