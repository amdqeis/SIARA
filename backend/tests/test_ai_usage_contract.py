from __future__ import annotations

import pytest

from app.core.config import get_settings
from app.integrations.ai.client import AIResponse, AIUsage, GeminiAIClient


@pytest.mark.anyio
async def test_generate_answer_with_usage_returns_provider_token_counts(monkeypatch) -> None:
    def fake_generate_sync(prompt: str) -> AIResponse:
        assert "Pertanyaan siswa:" in prompt
        return AIResponse(
            text="Jawaban dari Gemini.",
            usage=AIUsage(input_tokens=12, output_tokens=5, total_tokens=17),
        )

    monkeypatch.setattr(GeminiAIClient, "_generate_sync", staticmethod(fake_generate_sync))
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    get_settings.cache_clear()

    response = await GeminiAIClient().generate_answer_with_usage(
        "Apa itu fotosintesis?",
        ["Fotosintesis adalah proses tumbuhan membuat makanan."],
    )

    assert response.text == "Jawaban dari Gemini."
    assert response.usage.input_tokens == 12
    assert response.usage.output_tokens == 5
    assert response.usage.total_tokens == 17
    get_settings.cache_clear()
