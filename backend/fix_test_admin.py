with open("backend/tests/test_admin_subject_service.py", "r") as f:
    content = f.read()

content = content.replace(
    "from app.services.subject_service import SubjectService",
    "from app.services.subject_service import SubjectService\nfrom app.services.shared_delete_service import SharedDeleteService\nfrom app.services.teacher_service import TeacherService\nfrom app.services.student_service import StudentService"
)

# bulk delete
content = content.replace("service = SubjectService(session)  # type: ignore[arg-type]\n\n    result = await service.bulk_delete_school_users(", "service = SharedDeleteService(session)  # type: ignore[arg-type]\n\n    result = await service.bulk_delete_school_users(")
# delete teacher
content = content.replace("service = SubjectService(session)  # type: ignore[arg-type]\n\n    result = await service.delete_teacher(", "service = TeacherService(session)  # type: ignore[arg-type]\n\n    result = await service.delete_teacher(")
# delete student
content = content.replace("service = SubjectService(session)  # type: ignore[arg-type]\n\n    result = await service.delete_student(", "service = StudentService(session)  # type: ignore[arg-type]\n\n    result = await service.delete_student(")

with open("backend/tests/test_admin_subject_service.py", "w") as f:
    f.write(content)
