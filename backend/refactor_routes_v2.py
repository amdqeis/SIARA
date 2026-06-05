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
    
    # get_base_service, get_audit_log_service, etc.
    if service_name == "BaseService":
        getter_name = "get_base_service"
    else:
        getter_name = "get_" + re.sub(r'(?<!^)(?=[A-Z])', '_', service_name).lower()
        if getter_name.endswith("_service_service"):
            getter_name = getter_name[:-8] # Fix if duplicate, e.g. get_user_service_service -> get_user_service

    with open(filename, "r") as f:
        content = f.read()

    # Replace specific imports
    content = re.sub(r'from app\.api\.routes\.deps import[^\n]*get_mvp_service[^\n]*', f'from app.api.routes.deps import {getter_name}', content)
    content = re.sub(r'from app\.services\.mvp import MvpService', f'from app.services.{getter_name[4:]} import {service_name}', content)
    
    # Replace dependency types
    content = re.sub(r'MvpService = Depends\(get_mvp_service\)', f'{service_name} = Depends({getter_name})', content)
    
    # Also fix some background tasks in modules.py
    if basename == "modules.py":
        content = content.replace("MvpService.process_module_background", "ModuleService.process_module_background")
        content = content.replace("isinstance(service, MvpService)", f"isinstance(service, {service_name})")

    with open(filename, "w") as f:
        f.write(content)

print("Refactoring v2 done.")
