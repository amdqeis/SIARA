import re

with open("backend/tests/test_route_contracts.py", "r") as f:
    content = f.read()

# Replace import
content = content.replace(
    "from app.api.routes.deps import get_mvp_service",
    "from app.api.routes.deps import get_module_service, get_import_service, get_subject_service, get_chat_service, get_shared_delete_service"
)

# Function to replace within a test using regex
def replace_in_test(test_prefix, getter_name, content):
    import re
    # We will just replace get_mvp_service with getter_name for any test function starting with test_prefix
    # This regex looks for `async def {test_prefix}` and then replaces get_mvp_service inside it
    # But Python regex sub is easier if we just iterate lines
    lines = content.split('\n')
    inside_target = False
    for i, line in enumerate(lines):
        if line.startswith("async def test_") or line.startswith("def test_"):
            if test_prefix in line:
                inside_target = True
            else:
                inside_target = False
        if inside_target:
            lines[i] = line.replace("get_mvp_service", getter_name)
    return '\n'.join(lines)

content = replace_in_test("test_teacher_module_", "get_module_service", content)
content = replace_in_test("test_admin_module_", "get_module_service", content)
content = replace_in_test("test_module_processing_", "get_module_service", content)
content = replace_in_test("test_student_import_", "get_import_service", content)
content = replace_in_test("test_school_user_import_", "get_import_service", content)
content = replace_in_test("test_school_user_template_", "get_import_service", content)
content = replace_in_test("test_admin_subject", "get_subject_service", content)
content = replace_in_test("test_student_chat_message", "get_chat_service", content)
content = replace_in_test("test_bulk_delete_users", "get_shared_delete_service", content)

content = content.replace("modules_route.MvpService", "modules_route.ModuleService")

with open("backend/tests/test_route_contracts.py", "w") as f:
    f.write(content)

print("test_route_contracts.py fixed.")
