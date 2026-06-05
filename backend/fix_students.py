with open("backend/app/api/routes/students.py", "r") as f:
    content = f.read()

content = content.replace("from app.services.student_service import StudentService", "from app.services.student_service import StudentService\nfrom app.services.import_service import ImportService\nfrom app.api.routes.deps import get_import_service")

import re
content = re.sub(r'service: StudentService = Depends\(get_student_service\),\n    \) -> SuccessResponse:\n        filename = \(file\.filename or ""\)\.lower\(\)\n        content = await file\.read\(\)',
                 r'service: ImportService = Depends(get_import_service),\n    ) -> SuccessResponse:\n        filename = (file.filename or "").lower()\n        content = await file.read()',
                 content)

with open("backend/app/api/routes/students.py", "w") as f:
    f.write(content)
