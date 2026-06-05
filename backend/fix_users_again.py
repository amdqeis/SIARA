import re
with open("backend/app/api/routes/users.py", "r") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if "def import_school_users" in line:
        for j in range(i, i+10):
            if "service: ImportService = Depends(get_import_service)" in lines[j] or "service: SharedDeleteService" in lines[j]:
                lines[j] = "    service: ImportService = Depends(get_import_service),\n"
    if "def bulk_delete_users" in line:
        for j in range(i, i+10):
            if "service: ImportService = Depends(get_import_service)" in lines[j] or "service: SharedDeleteService" in lines[j]:
                lines[j] = "    service: SharedDeleteService = Depends(get_shared_delete_service),\n"
    
    # Restore the others!
    if "def list_users" in line or "def create_user" in line or "def get_user" in line or "def update_user" in line or "def delete_user" in line:
        for j in range(i, i+10):
            if "service: ImportService = Depends(get_import_service)" in lines[j] or "service: SharedDeleteService" in lines[j]:
                lines[j] = "    service: UserService = Depends(get_user_service),\n"
                
    # Fix the signature on list_users and get_user where it might be on the same line
    if "def list_users(" in line and "service:" in line:
        lines[i] = re.sub(r'service: [a-zA-Z]+Service = Depends\(get_[a-zA-Z_]+\)', 'service: UserService = Depends(get_user_service)', line)
    if "def get_user(" in line and "service:" in line:
        lines[i] = re.sub(r'service: [a-zA-Z]+Service = Depends\(get_[a-zA-Z_]+\)', 'service: UserService = Depends(get_user_service)', line)

with open("backend/app/api/routes/users.py", "w") as f:
    f.writelines(lines)

