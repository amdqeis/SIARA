import re
with open("backend/app/api/routes/users.py", "r") as f:
    content = f.read()

content = content.replace("from app.services.shared_delete_service import SharedDeleteService", "from app.services.student_service import StudentService")
content = content.replace("from app.api.routes.deps import get_import_service, get_shared_delete_service", "from app.api.routes.deps import get_import_service, get_student_service")
content = content.replace("service: SharedDeleteService = Depends(get_shared_delete_service)", "service: StudentService = Depends(get_student_service)")

with open("backend/app/api/routes/users.py", "w") as f:
    f.write(content)

with open("backend/tests/test_route_contracts.py", "r") as f:
    content = f.read()

content = content.replace("get_shared_delete_service", "get_student_service")

with open("backend/tests/test_route_contracts.py", "w") as f:
    f.write(content)

with open("backend/tests/test_admin_subject_service.py", "r") as f:
    content = f.read()

content = content.replace("from app.services.shared_delete_service import SharedDeleteService", "from app.services.class_service import ClassService")
content = content.replace("service = SharedDeleteService(session)", "service = StudentService(session)")

# And assign_subject_classes uses ClassService
content = content.replace("service = SubjectService(session)  # type: ignore[arg-type]\n\n    async def fake_require_subject", "service = ClassService(session)  # type: ignore[arg-type]\n\n    async def fake_require_subject")

with open("backend/tests/test_admin_subject_service.py", "w") as f:
    f.write(content)

