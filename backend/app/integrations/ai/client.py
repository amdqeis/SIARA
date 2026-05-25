from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import Protocol

from app.core.config import get_settings
from app.core.exceptions import BadRequestError, UpstreamServiceError, UpstreamTimeoutError

logger = logging.getLogger(__name__)

DEPRECATED_GEMINI_MODELS = {
    "gemini-1.5-flash": "gemini-2.5-flash",
}


class AIClient(Protocol):
    async def generate_answer(self, question: str, context: list[str]) -> str:
        """Generate an answer from a question and retrieved learning context."""


@dataclass(frozen=True)
class AIUsage:
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None


@dataclass(frozen=True)
class AIResponse:
    text: str
    usage: AIUsage


class StubAIClient:
    async def generate_answer(self, question: str, context: list[str]) -> str:
        raise NotImplementedError("AI provider belum dipilih.")


class GeminiAIClient:
    async def generate_answer(self, question: str, context: list[str]) -> str:
        response = await self.generate_answer_with_usage(question, context)
        return response.text

    async def generate_answer_with_usage(self, question: str, context: list[str]) -> AIResponse:
        from app.utils.retry_utils import retry_async
        
        settings = get_settings()
        if not settings.gemini_api_key:
            raise BadRequestError("GEMINI_API_KEY belum dikonfigurasi.")
        if not question.strip():
            raise BadRequestError("Pertanyaan wajib diisi.")

        prompt = self._build_prompt(question, context)

        try:
            # Wrap generate_content call with retry logic
            async def _call_gemini():
                return await asyncio.wait_for(
                    asyncio.to_thread(self._generate_sync, prompt),
                    timeout=settings.gemini_timeout_seconds,
                )
            
            response = await retry_async(
                _call_gemini,
                max_retries=3,
                base_delay=1.0,
            )
            
        except TimeoutError as exc:
            raise UpstreamTimeoutError("Gemini timeout.") from exc
        except BadRequestError:
            raise
        except Exception as exc:
            logger.warning("Gemini generate_content failed: %s", exc.__class__.__name__)
            raise UpstreamServiceError("AI service sedang tidak tersedia.") from exc

        normalized = response.text.strip()
        if not normalized:
            raise UpstreamServiceError("AI service mengembalikan response kosong.")
        return AIResponse(text=normalized, usage=response.usage)

    @staticmethod
    def _build_prompt(question: str, context: list[str]) -> str:
        context_text = "\n\n".join(context[:5]).strip()
        if not context_text:
            context_text = "Materi relevan belum ditemukan dalam modul yang tersedia."
        return (
            "Jawab sebagai asisten pembelajaran sekolah. Gunakan hanya konteks modul berikut. "
            "Jika konteks tidak cukup, katakan bahwa materi belum tersedia dalam modul.\n\n"
            f"Konteks:\n{context_text}\n\nPertanyaan siswa:\n{question.strip()}"
        )

    @staticmethod
    def _generate_sync(prompt: str) -> AIResponse:
        settings = get_settings()
        try:
            from google import genai
            from google.genai import errors, types
        except ImportError as exc:
            raise UpstreamServiceError("Dependency google-genai belum terinstall.") from exc

        model_name = GeminiAIClient._resolve_model_name(settings.gemini_model)
        client = genai.Client(api_key=settings.gemini_api_key)
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=settings.gemini_temperature,
                    max_output_tokens=settings.gemini_max_tokens,
                ),
            )
        except errors.ClientError as exc:
            raise UpstreamServiceError(GeminiAIClient._format_client_error(exc, model_name)) from exc
        usage_metadata = getattr(response, "usage_metadata", None)
        input_tokens = getattr(usage_metadata, "prompt_token_count", None)
        output_tokens = getattr(usage_metadata, "candidates_token_count", None)
        total_tokens = getattr(usage_metadata, "total_token_count", None)
        return AIResponse(
            text=str(getattr(response, "text", "") or ""),
            usage=AIUsage(
                input_tokens=int(input_tokens) if input_tokens is not None else None,
                output_tokens=int(output_tokens) if output_tokens is not None else None,
                total_tokens=int(total_tokens) if total_tokens is not None else None,
            ),
        )

    @staticmethod
    def _resolve_model_name(model_name: str) -> str:
        normalized = model_name.strip()
        replacement = DEPRECATED_GEMINI_MODELS.get(normalized)
        if replacement:
            logger.warning(
                "Configured Gemini model '%s' is deprecated; using '%s' instead.",
                normalized,
                replacement,
            )
            return replacement
        return normalized

    @staticmethod
    def _format_client_error(exc: Exception, model_name: str) -> str:
        details = getattr(exc, "message", "") or str(exc)
        if "not found" in details.lower():
            return f"Model Gemini '{model_name}' tidak tersedia untuk generateContent. Periksa GEMINI_MODEL."
        return f"Gemini request gagal: {details}"
