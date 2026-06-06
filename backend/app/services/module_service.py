"""
Module Service - Learning module management dan processing dengan AI
"""
from __future__ import annotations

import logging
import re
from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import asc, delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.common.text_extraction import extract_text_from_path
from app.core.constants import (
    ModuleProcessingStatus,
    ModuleStatus,
    UserRole,
)
from app.core.exceptions import (
    BadRequestError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UpstreamServiceError,
    UpstreamTimeoutError,
)
from app.core.rbac import CurrentUser
from app.db.session import get_session_factory
from app.integrations.vector.client import GeminiEmbeddingClient
from app.models.module_processing import ModuleChunk
from app.models.modules import LearningModule
from app.models.teachers import Teacher
from app.services.base_service import BaseService, row_to_dict

logger = logging.getLogger(__name__)


class ModuleService(BaseService):
    """Service untuk Learning Module management"""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    # ==== List & Get Operations ====

    async def list_teacher_modules(
        self,
        current_user: CurrentUser,
        *,
        page: int = 1,
        page_size: int = 20,
        class_id: int | None = None,
        subject_id: int | None = None,
        status: ModuleStatus | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """List modules untuk teacher"""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        teacher = await user_service._teacher_for_user(current_user.id)
        return await self._list_modules(
            teacher_id=teacher.id,
            page=page,
            page_size=page_size,
            class_id=class_id,
            subject_id=subject_id,
            status=status,
            start_date=start_date,
            end_date=end_date,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def list_admin_modules(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        class_id: int | None = None,
        subject_id: int | None = None,
        status: ModuleStatus | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """List semua modules untuk admin"""
        return await self._list_modules(
            page=page,
            page_size=page_size,
            class_id=class_id,
            subject_id=subject_id,
            status=status,
            start_date=start_date,
            end_date=end_date,
            sort_by=sort_by,
            sort_direction=sort_direction,
        )

    async def get_teacher_module(
        self, current_user: CurrentUser, module_id: int
    ) -> dict[str, Any]:
        """Get module detail untuk teacher"""
        module = await self._get_owned_module(current_user, module_id)
        return self._serialize_module(module)

    async def get_admin_module(self, module_id: int) -> dict[str, Any]:
        """Get module detail untuk admin"""
        module = await self._require_module(module_id)
        return self._serialize_module(module)

    async def list_module_chunks(self, module_id: int) -> list[dict[str, Any]]:
        """List chunks dari module"""
        rows = (
            await self.session.scalars(
                select(ModuleChunk)
                .where(ModuleChunk.module_id == module_id)
                .order_by(asc(ModuleChunk.page_number))
            )
        ).all()
        return [row_to_dict(row) for row in rows]

    # ==== Create & Update Operations ====

    async def create_module_for_teacher(
        self,
        current_user: CurrentUser,
        values: dict[str, Any],
        *,
        filename: str,
        content: bytes,
        content_type: str,
    ) -> dict[str, Any]:
        """Create module untuk teacher dengan file upload"""
        from app.services.teaching_assignment_service import (
            TeachingAssignmentService,
        )
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        teacher = await user_service._teacher_for_user(current_user.id)

        assignment_service = TeachingAssignmentService(self.session)
        await assignment_service._validate_teaching_assignment_scope(
            teacher.id, values["class_id"], values["subject_id"]
        )

        stored_file = await self.storage.save_module(filename, content, content_type)
        try:
            module = LearningModule(
                teacher_id=teacher.id,
                class_id=values["class_id"],
                subject_id=values["subject_id"],
                title=values["title"],
                description=values.get("description"),
                file_path=stored_file.file_path,
                original_filename=stored_file.original_filename,
                stored_filename=stored_file.stored_filename,
                file_size=stored_file.file_size,
                mime_type=stored_file.mime_type,
                status=ModuleStatus.PUBLISHED,
                processing_status=ModuleProcessingStatus.PENDING.value,
                processing_error=None,
                processed_at=None,
                chunk_count=0,
                rejection_reason=None,
            )
            self.session.add(module)
            await self._commit()
        except Exception:
            await self.session.rollback()
            await self.storage.delete_module(stored_file.file_path)
            raise

        module = await self._reload_module_for_response(module.id)
        data = self._serialize_module(module)
        await self._write_audit_log(
            user_id=current_user.id,
            action="UPLOAD_MODULE",
            target_type="modules",
            target_id=module.id,
            description=f"Upload modul {module.title}; processing dijalankan di background.",
        )
        return data

    async def update_teacher_module(
        self,
        current_user: CurrentUser,
        module_id: int,
        values: dict[str, Any],
        *,
        filename: str | None = None,
        content: bytes | None = None,
        content_type: str | None = None,
    ) -> dict[str, Any]:
        """Update module untuk teacher"""
        module = await self._get_owned_module(current_user, module_id)
        old_file_path = module.file_path

        for field in ("title", "description"):
            if values.get(field) is not None:
                setattr(module, field, values[field])

        if values.get("status") is not None:
            module.status = values["status"]

        new_file = None
        if (
            filename is not None
            and content is not None
            and content_type is not None
        ):
            new_file = await self.storage.save_module(filename, content, content_type)
            module.file_path = new_file.file_path
            module.original_filename = new_file.original_filename
            module.stored_filename = new_file.stored_filename
            module.file_size = new_file.file_size
            module.mime_type = new_file.mime_type
            module.processing_status = ModuleProcessingStatus.PENDING.value
            module.processing_error = None
            module.processed_at = None
            module.chunk_count = 0

        try:
            await self._commit()
        except Exception:
            await self.session.rollback()
            if new_file is not None:
                await self.storage.delete_module(new_file.file_path)
            raise

        if new_file is not None and old_file_path != new_file.file_path:
            await self.storage.delete_module(old_file_path)

        module = await self._reload_module_for_response(module.id)
        data = self._serialize_module(module)
        await self._write_audit_log(
            user_id=current_user.id,
            action="UPDATE_MODULE",
            target_type="modules",
            target_id=module_id,
        )
        return data

    async def delete_teacher_module(
        self, current_user: CurrentUser, module_id: int
    ) -> dict[str, Any]:
        """Delete module untuk teacher"""
        module = await self._get_owned_module(current_user, module_id)
        return await self._hard_delete_module(
            module,
            actor=current_user,
            action="DELETE_MODULE",
        )

    async def delete_admin_module(
        self, module_id: int, actor: CurrentUser
    ) -> dict[str, Any]:
        """Hard delete module untuk admin."""
        module = await self._require_module(module_id)
        return await self._hard_delete_module(
            module,
            actor=actor,
            action="ADMIN_DELETE_MODULE",
        )

    async def _hard_delete_module(
        self,
        module: LearningModule,
        *,
        actor: CurrentUser,
        action: str,
    ) -> dict[str, Any]:
        module_id = module.id
        file_path = module.file_path

        await self.session.execute(
            delete(ModuleChunk)
            .where(ModuleChunk.module_id == module_id)
            .execution_options(synchronize_session=False)
        )
        await self.session.execute(
            delete(LearningModule)
            .where(LearningModule.id == module_id)
            .execution_options(synchronize_session=False)
        )
        await self._commit()

        if file_path:
            await self.storage.delete_module(file_path)

        await self._write_audit_log(
            user_id=actor.id,
            action=action,
            target_type="modules",
            target_id=module_id,
        )
        return {"deleted": True, "id": module_id}

    async def archive_module(
        self, module_id: int, actor: CurrentUser
    ) -> dict[str, Any]:
        """Archive module"""
        module = await self._require_module(module_id)
        module.status = ModuleStatus.ARCHIVED
        await self._commit()
        module = await self._reload_module_for_response(module.id)
        await self._write_audit_log(
            user_id=actor.id,
            action="ARCHIVE_MODULE",
            target_type="modules",
            target_id=module_id,
        )
        return self._serialize_module(module)

    # ==== Processing Operations ====

    @staticmethod
    async def process_module_background(
        module_id: int, force_reindex: bool = False
    ) -> None:
        """Process module di background"""
        factory = get_session_factory()
        async with factory() as session:
            service = ModuleService(session)
            try:
                await service.process_module(module_id, force_reindex=force_reindex)
            except Exception as exc:
                logger.exception(
                    "Background processing modul gagal: module_id=%s force_reindex=%s error=%s",
                    module_id,
                    force_reindex,
                    exc.__class__.__name__,
                )
                await session.rollback()

    async def process_module(
        self, module_id: int, force_reindex: bool = False
    ) -> dict[str, Any]:
        """Process module untuk chunking dan embedding"""
        module = await self._require_module(module_id)

        if not force_reindex and await self.session.scalar(
            select(ModuleChunk.id).where(ModuleChunk.module_id == module.id)
        ):
            raise ConflictError("Modul sudah pernah diproses. Gunakan force_reindex.")

        await self._update_module_processing_state(
            module.id,
            status=ModuleProcessingStatus.PROCESSING,
            processing_error=None,
            processed_at=None,
            chunk_count=0 if force_reindex else module.chunk_count,
        )

        try:
            created = await self._process_module_entity(
                module, force_reindex=force_reindex
            )
            await self._update_module_processing_state(
                module.id,
                status=ModuleProcessingStatus.PROCESSED,
                processing_error=None,
                processed_at=datetime.now(UTC),
                chunk_count=len(created),
            )
            return {"processed_chunks": len(created), "module_id": module_id}
        except Exception as exc:
            await self.session.rollback()
            await self._update_module_processing_state(
                module.id,
                status=ModuleProcessingStatus.FAILED,
                processing_error=self._processing_error_message(exc),
                processed_at=None,
            )
            raise

    async def authorize_module_download(
        self, current_user: CurrentUser, module_id: int
    ) -> dict[str, str]:
        """Authorize module download"""
        module = await self._require_module(module_id)

        if current_user.role == UserRole.ADMIN:
            return {
                "file_path": module.file_path,
                "mime_type": module.mime_type,
            }

        if current_user.role == UserRole.TEACHER:
            from app.services.user_service import UserService

            user_service = UserService(self.session)
            teacher = await user_service._teacher_for_user(current_user.id)
            if module.teacher_id != teacher.id:
                raise ForbiddenError(
                    "Guru hanya dapat mengunduh modul miliknya sendiri."
                )
            return {
                "file_path": module.file_path,
                "mime_type": module.mime_type,
            }

        raise ForbiddenError("Siswa tidak memiliki akses unduh modul.")

    # ==== Helper Methods ====

    async def _list_modules(
        self,
        *,
        teacher_id: int | None = None,
        page: int = 1,
        page_size: int = 20,
        class_id: int | None = None,
        subject_id: int | None = None,
        status: ModuleStatus | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
        sort_by: str | None = None,
        sort_direction: str = "desc",
    ) -> dict[str, Any]:
        """List modules dengan filters dan pagination"""
        stmt = select(LearningModule).options(
            selectinload(LearningModule.teacher).selectinload(Teacher.user),
            selectinload(LearningModule.school_class),
            selectinload(LearningModule.subject),
        )
        count_stmt = select(func.count()).select_from(LearningModule)

        filters = []
        if teacher_id is not None:
            filters.append(LearningModule.teacher_id == teacher_id)
        if class_id is not None:
            filters.append(LearningModule.class_id == class_id)
        if subject_id is not None:
            filters.append(LearningModule.subject_id == subject_id)
        if status is not None:
            filters.append(LearningModule.status == status)
        if start_date is not None:
            filters.append(LearningModule.created_at >= start_date)
        if end_date is not None:
            filters.append(
                LearningModule.created_at
                < datetime.combine(end_date, datetime.max.time(), tzinfo=UTC)
            )

        if filters:
            stmt = stmt.where(*filters)
            count_stmt = count_stmt.where(*filters)

        stmt = self._apply_sorting(stmt, LearningModule, sort_by, sort_direction)
        total = await self.session.scalar(count_stmt) or 0
        rows = (
            await self.session.scalars(
                stmt.offset((page - 1) * page_size).limit(page_size)
            )
        ).all()

        return {
            "items": [self._serialize_module(row) for row in rows],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def _require_module(self, module_id: int) -> LearningModule:
        """Get module atau raise error"""
        stmt = (
            select(LearningModule)
            .options(
                selectinload(LearningModule.teacher).selectinload(Teacher.user),
                selectinload(LearningModule.school_class),
                selectinload(LearningModule.subject),
            )
            .where(LearningModule.id == module_id)
        )
        module = await self.session.scalar(stmt)
        if module is None or module.deleted_at is not None:
            raise NotFoundError("Modul tidak ditemukan.")
        return module

    async def _reload_module_for_response(self, module_id: int) -> LearningModule:
        """Reload module dengan relasi yang sudah eager-loaded."""
        stmt = (
            select(LearningModule)
            .options(
                selectinload(LearningModule.teacher).selectinload(Teacher.user),
                selectinload(LearningModule.school_class),
                selectinload(LearningModule.subject),
            )
            .where(LearningModule.id == module_id)
        )
        module = await self.session.scalar(stmt)
        if module is None or module.deleted_at is not None:
            raise NotFoundError("Modul tidak ditemukan.")
        return module

    async def _get_owned_module(
        self, current_user: CurrentUser, module_id: int
    ) -> LearningModule:
        """Get module yang dimiliki teacher"""
        from app.services.user_service import UserService

        user_service = UserService(self.session)
        teacher = await user_service._teacher_for_user(current_user.id)
        module = await self._require_module(module_id)
        if module.teacher_id != teacher.id:
            raise ForbiddenError("Guru hanya dapat mengakses modul miliknya sendiri.")
        return module

    async def _process_module_entity(
        self,
        module: LearningModule,
        *,
        force_reindex: bool = False,
        source_text: str | None = None,
    ) -> list[ModuleChunk]:
        """Process module entity dengan chunking dan embedding"""
        if module.status != ModuleStatus.PUBLISHED:
            raise ConflictError("Hanya modul published yang dapat diproses untuk AI.")

        if force_reindex:
            await self.session.execute(
                delete(ModuleChunk).where(ModuleChunk.module_id == module.id)
            )
            await self._update_module_processing_state(
                module.id,
                status=ModuleProcessingStatus.PROCESSING,
                processing_error=None,
                processed_at=None,
                chunk_count=0,
            )

        text = (
            source_text
            if source_text is not None
            else extract_text_from_path(module.file_path)
        )
        chunks = self._chunk_text(text)
        if not chunks:
            raise BadRequestError("File modul tidak memiliki teks yang dapat diproses.")

        embedding_client = GeminiEmbeddingClient()
        created: list[ModuleChunk] = []
        batch_size = 10

        for page_number, content in enumerate(chunks, start=1):
            chunk = ModuleChunk(
                module_id=module.id, content=content, page_number=page_number
            )
            self.session.add(chunk)
            await self.session.flush()
            chunk.embedding_id = await embedding_client.index_chunk(chunk.id, content)

            try:
                embedding = await embedding_client.embed_text(content)
                chunk.embedding_values = embedding
                chunk.embedding_vector = embedding
            except (
                BadRequestError,
                UpstreamServiceError,
                UpstreamTimeoutError,
            ):
                chunk.embedding_values = None
                chunk.embedding_vector = None

            created.append(chunk)
            if len(created) % batch_size == 0:
                await self._update_module_processing_state(
                    module.id,
                    status=ModuleProcessingStatus.PROCESSING,
                    processing_error=None,
                    processed_at=None,
                    chunk_count=len(created),
                )

        if created:
            await self._update_module_processing_state(
                module.id,
                status=ModuleProcessingStatus.PROCESSING,
                processing_error=None,
                processed_at=None,
                chunk_count=len(created),
            )

        return created

    async def _update_module_processing_state(
        self,
        module_id: int,
        *,
        status: ModuleProcessingStatus,
        processing_error: str | None,
        processed_at: datetime | None,
        chunk_count: int | None = None,
    ) -> None:
        """Update module processing state"""
        values: dict[str, Any] = {
            "processing_status": status.value,
            "processing_error": processing_error,
            "processed_at": processed_at,
        }
        if chunk_count is not None:
            values["chunk_count"] = chunk_count

        await self.session.execute(
            update(LearningModule)
            .where(LearningModule.id == module_id)
            .values(**values)
        )
        await self._commit()

    def _serialize_module(self, module: LearningModule) -> dict[str, Any]:
        """Serialize module model"""
        data = row_to_dict(module)
        data["file_url"] = self.storage.build_public_url(module.file_path)
        data["processing_status"] = module.processing_status
        data["processing_error"] = module.processing_error
        data["processed_at"] = (
            module.processed_at.isoformat() if module.processed_at else None
        )
        data["chunk_count"] = module.chunk_count
        data["teacher_name"] = getattr(getattr(module.teacher, "user", None), "name", None)
        data["teacher_nip"] = getattr(module.teacher, "nip", None)
        data["class_name"] = getattr(module.school_class, "name", None)
        data["subject_name"] = getattr(module.subject, "name", None)
        data["subject_code"] = getattr(module.subject, "code", None)
        return data

    @staticmethod
    def _chunk_text(
        text: str, chunk_size: int = 800, overlap: int = 80
    ) -> list[str]:
        """Chunk text dengan sentence awareness dan overlap"""
        normalized = " ".join(text.split())
        if not normalized:
            return []

        # Split by sentence boundaries
        sentences = re.split(r'(?<=[.!?])\s+|\n\n+', normalized)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            # Fallback: if no sentence boundaries found, use fixed-size chunks
            return [
                normalized[i : i + chunk_size]
                for i in range(0, len(normalized), chunk_size)
            ]

        chunks: list[str] = []
        current_chunk: list[str] = []
        current_length = 0

        for sentence in sentences:
            sentence_len = len(sentence)
            if current_length + sentence_len > chunk_size and current_chunk:
                chunk_text = " ".join(current_chunk)
                if len(chunk_text) >= 50:
                    chunks.append(chunk_text)

                # Keep last sentence(s) for overlap
                overlap_sentences: list[str] = []
                overlap_length = 0
                for s in reversed(current_chunk):
                    if overlap_length + len(s) <= overlap:
                        overlap_sentences.insert(0, s)
                        overlap_length += len(s) + 1
                    else:
                        break

                current_chunk = overlap_sentences
                current_length = sum(len(s) for s in current_chunk) + len(
                    current_chunk
                )

            current_chunk.append(sentence)
            current_length += sentence_len + 1

        if current_chunk:
            chunk_text = " ".join(current_chunk)
            if len(chunk_text) >= 50:
                chunks.append(chunk_text)

        return chunks
