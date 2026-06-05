import re

with open("backend/app/api/routes/users.py", "r") as f:
    content = f.read()

# Fix import
content = content.replace("from app.services.user_service import UserService", "from app.services.user_service import UserService\nfrom app.services.import_service import ImportService\nfrom app.services.shared_delete_service import SharedDeleteService\nfrom app.api.routes.deps import get_import_service, get_shared_delete_service")

# Fix import_school_users
content = re.sub(r'service: UserService = Depends\(get_user_service\),\n    \) -> SuccessResponse:\n        filename = \(file\.filename or ""\)\.lower\(\)\n        if not filename\.endswith\("\.xlsx"\):\n            raise BadRequestError\("Import user sekolah hanya mendukung file XLSX\."\)\n        return SuccessResponse\(\n            data=await service\.import_school_users_from_excel\(',
r'service: ImportService = Depends(get_import_service),\n    ) -> SuccessResponse:\n        filename = (file.filename or "").lower()\n        if not filename.endswith(".xlsx"):\n            raise BadRequestError("Import user sekolah hanya mendukung file XLSX.")\n        return SuccessResponse(\n            data=await service.import_school_users_from_excel(', content)

# Fix bulk_delete_users
content = re.sub(r'service: UserService = Depends\(get_user_service\),\n    \) -> SuccessResponse:\n        return SuccessResponse\(\n            data=await service\.bulk_delete_school_users\(',
r'service: SharedDeleteService = Depends(get_shared_delete_service),\n    ) -> SuccessResponse:\n        return SuccessResponse(\n            data=await service.bulk_delete_school_users(', content)

with open("backend/app/api/routes/users.py", "w") as f:
    f.write(content)
