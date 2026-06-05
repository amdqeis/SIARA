from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.routes.deps import get_teaching_assignment_service
from app.common.responses import SuccessResponse
from app.core.constants import UserRole
from app.core.rbac import CurrentUser, require_roles
from app.models.classes import SchoolClass
from app.models.teaching_assignments import TeachingAssignment
from app.schemas.teaching_assignments import (
    TeachingAssignmentCreate,
    TeachingAssignmentUpdate,
)
from app.services.teaching_assignment_service import TeachingAssignmentService, row_to_dict

router = APIRouter()


@router.get(
    "/admin/teaching-assignments",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def list_teaching_assignments(
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.list_rows(TeachingAssignment))


@router.post(
    "/admin/teaching-assignments",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def create_teaching_assignment(
    payload: TeachingAssignmentCreate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.create_teaching_assignment(payload.model_dump(), actor=current_user)
    )


@router.put(
    "/admin/teaching-assignments/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def update_teaching_assignment(
    id: int,
    payload: TeachingAssignmentUpdate,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    return SuccessResponse(
        data=await service.update_teaching_assignment(id, payload.model_dump(), actor=current_user)
    )


@router.delete(
    "/admin/teaching-assignments/{id}",
    response_model=SuccessResponse,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
async def delete_teaching_assignment(
    id: int,
    current_user: CurrentUser = Depends(require_roles(UserRole.ADMIN)),
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    return SuccessResponse(data=await service.delete_teaching_assignment(id, actor=current_user))


@router.get("/teacher/teaching-assignments", response_model=SuccessResponse)
async def list_my_teaching_assignments(
    current_user: CurrentUser = Depends(require_roles(UserRole.TEACHER)),
    service: TeachingAssignmentService = Depends(get_teaching_assignment_service),
) -> SuccessResponse:
    teacher = await service._teacher_for_user(current_user.id)
    stmt = (
        select(TeachingAssignment)
        .where(TeachingAssignment.teacher_id == teacher.id)
        .where(TeachingAssignment.deleted_at.is_(None))
        .options(
            selectinload(TeachingAssignment.school_class).selectinload(SchoolClass.students),
            selectinload(TeachingAssignment.subject),
        )
    )
    rows = (await service.session.scalars(stmt)).all()
    assignments = []
    for row in rows:
        serialized = row_to_dict(row)
        serialized["class_name"] = row.school_class.name if row.school_class else "Kelas Asing"
        serialized["subject_name"] = row.subject.name if row.subject else "Mata Pelajaran Asing"
        serialized["is_homeroom"] = (row.school_class.homeroom_teacher_id == teacher.id) if row.school_class else False
        serialized["total_students"] = len(row.school_class.students) if row.school_class else 0
        assignments.append(serialized)
    return SuccessResponse(data=assignments)
