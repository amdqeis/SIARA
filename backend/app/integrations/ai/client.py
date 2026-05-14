from __future__ import annotations

from typing import Protocol


class AIClient(Protocol):
    async def generate_answer(self, question: str, context: list[str]) -> str:
        """Generate an answer from a question and retrieved learning context."""


class StubAIClient:
    async def generate_answer(self, question: str, context: list[str]) -> str:
        raise NotImplementedError("AI provider belum dipilih.")
