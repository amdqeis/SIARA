"""
Dokumentasi Rekonstruksi MVP.py - Struktur Services Baru
===============================================

File MVP.py yang semula berisi 3425 baris telah di-refactor menjadi 14 service files terpisah
dengan clear separation of concerns dan dependencies yang minimal.

## Struktur Services

### 1. Base Services (Shared)
- **base_service.py**: Base class dengan utility methods generic
  - row_to_dict(): Convert model ke dict
  - _commit(): Transaction handling dengan error
  - _write_audit_log(): Audit logging
  - Sorting, filtering, utility helpers

- **shared_delete_service.py**: Shared delete operations
  - _delete_school_user_references(): Cleanup user references

### 2. User Management
- **user_service.py**: User CRUD dan helper methods
  - CRUD operations: list, get, create, update, delete
  - _student_for_user(): Get student dari user
  - _teacher_for_user(): Get teacher dari user

- **teacher_service.py**: Teacher-specific operations
  - list_teachers(), get_teacher_detail(), create_teacher(), update_teacher(), delete_teacher()
  - _hard_delete_teacher(): Cleanup teacher dengan relasi
  - _serialize_teacher()

- **student_service.py**: Student-specific operations
  - list_students(), get_student_detail(), create_student(), update_student(), delete_student()
  - bulk_delete_school_users(): Bulk delete dengan filtering
  - _hard_delete_student(): Cleanup student dengan chat/migration
  - _serialize_student()

### 3. Academic Structure
- **class_service.py**: School class management
  - _require_class(), _ensure_subject_available()
  - list_student_subjects(), create_class_subject(), assign_subject_classes()

- **subject_service.py**: Subject management
  - list_admin_subjects(), get_admin_subject_detail()
  - create_subject(), update_subject(), delete_subject()
  - activate_academic_year()
  - _normalize_subject_values(), _assert_subject_uniqueness()

- **teaching_assignment_service.py**: Teacher assignments
  - create_teaching_assignment(), update_teaching_assignment(), delete_teaching_assignment()
  - _validate_teaching_assignment_scope()

### 4. Data Import
- **import_service.py**: Bulk import operations (3000+ lines)
  - import_students_from_csv/xlsx()
  - import_school_users_from_excel()
  - _import_students_from_rows()
  - Validation methods: _validate_admin/teacher/student_import_row()
  - Lookup builders: _build_class_lookup(), _build_subject_lookup(), etc
  - CSV/XLSX parsing: _parse_csv_rows(), _parse_xlsx_rows()
  - Email & domain validation dengan deduplication

### 5. Learning Modules  
- **module_service.py**: Module management dengan AI processing
  - list_teacher_modules(), list_admin_modules()
  - create_module_for_teacher(), update_teacher_module(), delete_teacher_module()
  - process_module(), process_module_background()
  - archive_module(), authorize_module_download()
  - Text chunking dengan overlap: _chunk_text()
  - _process_module_entity(): Embedding dan chunking

### 6. Chat System
- **chat_service.py**: Chat sessions dan messages
  - create_chat_session(), list_my_chat_sessions(), get_chat_session()
  - create_chat_message(): Message creation dengan AI response
  - get_my_chat_limit(), list_chat_limits()
  - _consume_chat_limit(), _get_or_create_limit()
  - _retrieve_context(): Vector + keyword search
  - _generate_ai_answer(): AI response dengan token tracking

- **chat_history_service.py**: Chat history viewing dan analytics
  - list_admin_chat_history(), list_teacher_chat_history(), list_student_chat_history()
  - dashboard_summary(): Role-based dashboard
  - _admin_dashboard(), _teacher_dashboard(), _student_dashboard()
  - _serialize_chat_session(): Complex serialization

### 7. Operations & Reporting
- **migration_export_moderation_service.py**: Multiple operations
  - MigrationService: preview_migration(), confirm_migration(), list_class_migrations()
  - ExportService: create_chat_history_export(), _write_pdf()
  - ModerationService: check_moderation(), list_moderation_violations()
                      _moderate_question(), _log_moderation_violation()
                      list_audit_logs()

## Dependency Graph

user_service (base)
├── teacher_service (user_service)
├── student_service (user_service, class_service, shared_delete_service)
│
class_service (base)
├── subject_service (base)
└── teaching_assignment_service (class_service, user_service)
│
import_service (base, user_service, student_service, subject_service, etc)
│
module_service (base, user_service, teaching_assignment_service)
│
chat_service (base, user_service, class_service, moderation_service)
│
chat_history_service (base, user_service)
│
migration_export_moderation_service (base, chat_history_service)

## How to Use in Routes

```python
from app.services.teacher_service import TeacherService
from app.services.student_service import StudentService
from app.services.subject_service import SubjectService
from app.services.module_service import ModuleService
from app.services.chat_service import ChatService

@router.get("/teachers")
async def list_teachers(session: AsyncSession):
    service = TeacherService(session)
    return await service.list_teachers()

@router.post("/students")
async def create_student(payload: CreateStudentSchema, session: AsyncSession):
    service = StudentService(session)
    return await service.create_student(payload.dict())

@router.post("/modules/{module_id}/process")
async def process_module(module_id: int, session: AsyncSession):
    service = ModuleService(session)
    return await service.process_module(module_id)

@router.post("/chat-sessions")
async def create_chat(payload: CreateChatSchema, current_user: CurrentUser, session: AsyncSession):
    service = ChatService(session)
    return await service.create_chat_session(current_user, payload.dict())
```

## Konstanta dan Enums

File ini menggunakan beberapa enums dari app.core.constants:
- UserRole: ADMIN, TEACHER, STUDENT
- ModuleStatus: PUBLISHED, ARCHIVED
- ModuleProcessingStatus: PENDING, PROCESSING, PROCESSED, FAILED
- MessageSenderType: STUDENT, AI
- MigrationMode: SELECTED, EXCLUDE, ALL
- ExportType: CHAT_HISTORY_PDF

## Error Handling

Semua services mewarisi dari BaseService dan menggunakan exception handling yang konsisten:
- NotFoundError: Resource tidak ditemukan
- BadRequestError: Input validation error
- ConflictError: Business logic conflict
- ForbiddenError: Authorization denied
- RateLimitError: Rate limit exceeded
- UpstreamServiceError/UpstreamTimeoutError: AI service error

## Best Practices Diimplementasikan

1. **Single Responsibility**: Setiap service fokus pada satu domain
2. **DRY (Don't Repeat Yourself)**: Shared logic di base_service
3. **Soft Delete**: Models dengan deleted_at field handled otomatis
4. **Audit Logging**: Semua operasi penting ter-log
5. **Transaction Safety**: Proper rollback pada error
6. **Lazy Loading Prevention**: Explicit selectinload() untuk relations
7. **Token Efficiency**: AI response dengan token tracking
8. **Vector Search with Fallback**: Embedding + keyword search
9. **Input Validation**: Comprehensive validation di import service
10. **Type Hints**: Full type hints di semua methods

## Migration Notes

Original MVP.py methods dipindahkan ke services baru tanpa mengubah logic atau alur.
Semua method signatures tetap sama untuk backward compatibility dengan existing routes.

Jika ada route yang menggunakan:
  - service = MvpService(session)
  
Seharusnya diubah ke:
  - service = TeacherService(session)  # atau service lainnya sesuai domain

## Testing

Setiap service bisa di-test secara independen:

```python
import pytest
from app.services.teacher_service import TeacherService
from sqlalchemy.ext.asyncio import AsyncSession

@pytest.mark.asyncio
async def test_create_teacher(session: AsyncSession):
    service = TeacherService(session)
    result = await service.create_teacher({
        "name": "John Doe",
        "email": "john@example.com",
        "password": "secure123",
        "nip": "123456"
    })
    assert result["name"] == "John Doe"
```

## Performance Considerations

1. **Module Processing**: Run in background dengan asyncio
2. **Vector Search**: Cached embeddings di database
3. **Chat History**: Pagination required untuk large datasets
4. **Import Operations**: Batch processing untuk bulk operations
5. **Audit Logs**: Consider archival strategy untuk old logs
"""
