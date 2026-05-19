from __future__ import annotations

import asyncio
import hashlib
import logging
from typing import Protocol
from uuid import UUID

from app.core.config import get_settings
from app.core.exceptions import BadRequestError, UpstreamServiceError, UpstreamTimeoutError

logger = logging.getLogger(__name__)


class VectorSearchClient(Protocol):
    async def index_chunk(self, chunk_id: UUID, content: str) -> str:
        """Index a module chunk and return provider-specific embedding id."""

    async def search(
        self,
        query: str,
        class_id: UUID,
        subject_id: UUID,
        limit: int = 5,
    ) -> list[UUID]:
        """Return relevant module chunk ids for a class and subject."""


class StubVectorSearchClient:
    async def index_chunk(self, chunk_id: UUID, content: str) -> str:
        raise NotImplementedError("Vector provider belum diimplementasikan.")

    async def search(
        self,
        query: str,
        class_id: UUID,
        subject_id: UUID,
        limit: int = 5,
    ) -> list[UUID]:
        raise NotImplementedError("Vector provider belum diimplementasikan.")


class GeminiEmbeddingClient:
    async def embed_text(self, content: str) -> list[float]:
        settings = get_settings()
        if not settings.gemini_api_key:
            raise BadRequestError("GEMINI_API_KEY belum dikonfigurasi.")
        if not content.strip():
            raise BadRequestError("Konten embedding wajib diisi.")

        try:
            return await asyncio.wait_for(
                asyncio.to_thread(self._embed_sync, content),
                timeout=settings.gemini_timeout_seconds,
            )
        except TimeoutError as exc:
            raise UpstreamTimeoutError("Gemini embedding timeout.") from exc
        except BadRequestError:
            raise
        except Exception as exc:
            logger.warning("Gemini embed_content failed: %s", exc.__class__.__name__)
            raise UpstreamServiceError("Vector service sedang tidak tersedia.") from exc

    async def index_chunk(self, chunk_id: UUID, content: str) -> str:
        digest = hashlib.sha256(f"{chunk_id}:{content}".encode()).hexdigest()[:32]
        return f"gemini:{digest}"

    async def search(
        self,
        query: str,
        class_id: UUID,
        subject_id: UUID,
        limit: int = 5,
    ) -> list[UUID]:
        raise NotImplementedError("Search vector membutuhkan repository database.")

    @staticmethod
    def _embed_sync(content: str) -> list[float]:
        settings = get_settings()
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise UpstreamServiceError("Dependency google-genai belum terinstall.") from exc

        client = genai.Client(api_key=settings.gemini_api_key)
        result = client.models.embed_content(
            model=settings.gemini_embedding_model,
            contents=content,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT",
                output_dimensionality=settings.gemini_embedding_dimensions,
            ),
        )
        embeddings = getattr(result, "embeddings", None) or []
        if not embeddings:
            raise UpstreamServiceError("Gemini embedding response kosong.")
        values = getattr(embeddings[0], "values", None)
        if not values:
            raise UpstreamServiceError("Gemini embedding response tidak valid.")
        return [float(value) for value in values]
