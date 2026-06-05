import os
import re

routes_dir = "app/api/routes"

service_map = {
    "academic_years.py": "BaseService",
    "audit_logs.py": "AuditLogService",
    "auth.py": None,
    "chat.py": "ChatService",
    "chat_history.py": "ChatHistoryService",
    "chat_limits.py": "ChatService",
    "class_migrations.py": "MigrationService",
    "classes.py": "ClassService",
    "dashboards.py": "DashboardService",
    "exports.py": "ExportService",
    "files.py": "BaseService",
    "moderation.py": "ModerationService",
    "module_processing.py": "ModuleService",
    "modules.py": "ModuleService",
    "students.py": "StudentService",
    "subjects.py": "SubjectService",
    "teachers.py": "TeacherService",
    "teaching_assignments.py": "TeachingAssignmentService",
    "users.py": "UserService"
}

# Special cases:
# students.py uses import_service as well? 
# let's check students.py imports:
# if students.py uses import_students_from_csv, it is in StudentService! I checked earlier, wait, I checked import_service.py for import_school_users_from_excel. 
# Let me just check if we can just use StudentService. Yes, student_service.py has import_students_from_csv etc (copied from mvp). 

import glob
for filename in glob.glob(os.path.join(routes_dir, "*.py")):
    basename = os.path.basename(filename)
    if basename in ["__init__.py", "deps.py", "auth.py", "files.py"]:
        continue
    
    service_name = service_map.get(basename, "BaseService")
    getter_name = "get_" + re.sub(r'(?<!^)(?=[A-Z])', '_', service_name).lower()
    
    with open(filename, "r") as f:
        content = f.read()
    
    # 1. Replace imports
    content = re.sub(r'from app\.api\.routes\.deps import get_mvp_service', f'from app.api.routes.deps import {getter_name}', content)
    content = re.sub(r'from app\.services\.mvp import MvpService', f'from app.services.{getter_name[4:]} import {service_name}', content)
    
    # Also handle some edge case imports if any
    content = re.sub(r'from app\.services\.mvp', f'from app.services.{getter_name[4:]}', content)
    
    # 2. Replace Dependency Injection
    content = re.sub(r'service:\s*MvpService\s*=\s*Depends\(get_mvp_service\)', f'service: {service_name} = Depends({getter_name})', content)
    content = re.sub(r'service: MvpService = Depends\(get_mvp_service\)', f'service: {service_name} = Depends({getter_name})', content)
    
    with open(filename, "w") as f:
        f.write(content)

print("Refactoring done.")
