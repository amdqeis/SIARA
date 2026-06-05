import os
import re
import glob

routes_dir = "app/api/routes"

service_map = {
    "academic_years.py": "BaseService",
    "audit_logs.py": "AuditLogService",
    "chat.py": "ChatService",
    "chat_history.py": "ChatHistoryService",
    "chat_limits.py": "ChatService",
    "class_migrations.py": "MigrationService",
    "classes.py": "ClassService",
    "dashboards.py": "DashboardService",
    "exports.py": "ExportService",
    "moderation.py": "ModerationService",
    "module_processing.py": "ModuleService",
    "modules.py": "ModuleService",
    "students.py": "StudentService",
    "subjects.py": "SubjectService",
    "teachers.py": "TeacherService",
    "teaching_assignments.py": "TeachingAssignmentService",
    "users.py": "UserService"
}

for filename in glob.glob(os.path.join(routes_dir, "*.py")):
    basename = os.path.basename(filename)
    if basename not in service_map:
        continue
        
    service_name = service_map[basename]
    
    if service_name == "BaseService":
        getter_name = "get_base_service"
    else:
        getter_name = "get_" + re.sub(r'(?<!^)(?=[A-Z])', '_', service_name).lower()
        if getter_name.endswith("_service_service"):
            getter_name = getter_name[:-8]

    with open(filename, "r") as f:
        content = f.read()

    # Generic replace
    content = re.sub(r'\bget_mvp_service\b', getter_name, content)
    content = re.sub(r'\bMvpService\b', service_name, content)
    
    # Clean up imports
    content = re.sub(rf'from app\.services\.mvp import {service_name}', f'from app.services.{getter_name[4:]} import {service_name}', content)

    with open(filename, "w") as f:
        f.write(content)

print("Refactoring v4 done.")
