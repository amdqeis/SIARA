"""
Script untuk verify bahwa semua services bisa di-import tanpa error
"""
import asyncio
import sys


async def main():
    """Test imports dari semua services"""
    try:
        print("Importing base_service...")
        from app.services.base_service import BaseService
        print("✓ base_service imported")

        print("Importing user_service...")
        from app.services.user_service import UserService
        print("✓ user_service imported")

        print("Importing teacher_service...")
        from app.services.teacher_service import TeacherService
        print("✓ teacher_service imported")

        print("Importing student_service...")
        from app.services.student_service import StudentService
        print("✓ student_service imported")

        print("Importing class_service...")
        from app.services.class_service import ClassService
        print("✓ class_service imported")

        print("Importing subject_service...")
        from app.services.subject_service import SubjectService
        print("✓ subject_service imported")

        print("Importing teaching_assignment_service...")
        from app.services.teaching_assignment_service import TeachingAssignmentService
        print("✓ teaching_assignment_service imported")

        print("Importing shared_delete_service...")
        from app.services.shared_delete_service import SharedDeleteService
        print("✓ shared_delete_service imported")

        print("Importing import_service...")
        from app.services.import_service import ImportService
        print("✓ import_service imported")

        print("Importing module_service...")
        from app.services.module_service import ModuleService
        print("✓ module_service imported")

        print("Importing chat_service...")
        from app.services.chat_service import ChatService
        print("✓ chat_service imported")

        print("Importing chat_history_service...")
        from app.services.chat_history_service import ChatHistoryService
        print("✓ chat_history_service imported")

        print("Importing migration/export/moderation services...")
        from app.services.migration_export_moderation_service import (
            MigrationService,
            ExportService,
            ModerationService,
        )
        print("✓ migration_export_moderation_service imported")

        print("\n✅ All services imported successfully!")
        return 0

    except ImportError as e:
        print(f"\n❌ Import error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
