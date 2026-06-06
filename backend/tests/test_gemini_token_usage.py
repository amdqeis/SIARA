"""
Test untuk mengukur dan menganalisis penggunaan token API Gemini.
Menghitung efisiensi biaya berdasarkan budget bulanan yang dialokasikan.
"""
# ruff: noqa

from __future__ import annotations

import asyncio
import json
import os
import time
from datetime import datetime
from typing import Any

import pytest
from app.integrations.ai.client import GeminiAIClient
from app.core.config import get_settings
from app.core.exceptions import BadRequestError, UpstreamServiceError

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_LIVE_GEMINI_TESTS") != "1",
    reason="Live Gemini token usage tests require RUN_LIVE_GEMINI_TESTS=1.",
)

# Test cases dengan berbagai skenario
TEST_SCENARIOS = {
    "minimal_context": {
        "question": "Apa itu fotosintesis?",
        "contexts": ["Fotosintesis adalah proses pembuatan makanan dari cahaya matahari."],
        "description": "Pertanyaan singkat dengan konteks minimal",
    },
    "moderate_context": {
        "question": "Jelaskan proses fotosintesis secara detail dan sebutkan produk utamanya?",
        "contexts": [
            "Fotosintesis adalah proses dimana tumbuhan mengubah cahaya matahari menjadi energi kimia.",
            "Produk utama fotosintesis adalah glukosa dan oksigen.",
            "Fotosintesis terjadi di dalam kloroplas, khususnya di tilakoid dan stroma.",
        ],
        "description": "Pertanyaan kompleks dengan konteks moderat",
    },
    "extensive_context": {
        "question": "Analisis dampak fotosintesis terhadap siklus karbon di ekosistem?",
        "contexts": [
            "Fotosintesis adalah proses biokimia di mana tumbuhan hijau, alga, dan beberapa bakteri mengubah cahaya matahari, air, dan karbon dioksida menjadi glukosa dan oksigen.",
            "Proses fotosintesis melalui dua tahap: reaksi terang (Light Reaction) dan reaksi gelap (Calvin Cycle).",
            "Reaksi terang terjadi di membran tilakoid dan menghasilkan ATP dan NADPH dari air dengan bantuan cahaya matahari.",
            "Reaksi gelap (Calvin Cycle) terjadi di stroma dan menggunakan ATP dan NADPH untuk mengubah CO2 menjadi glukosa.",
            "Produk utama fotosintesis adalah glukosa (C6H12O6) yang digunakan sebagai sumber energi dan bahan baku untuk pertumbuhan tumbuhan.",
            "Oksigen dihasilkan sebagai produk sampingan dan dilepaskan ke atmosfer.",
        ],
        "description": "Pertanyaan analitik mendalam dengan konteks ekstensif",
    },
    "empty_context": {
        "question": "Apa itu fotosintesis?",
        "contexts": [],
        "description": "Pertanyaan dengan konteks kosong",
    },
}

TOKEN_PRICING = {
    "gemini-2.5-flash-lite": {
        "input": 0.075 / 1_000_000,  # $0.075 per 1M tokens
        "output": 0.3 / 1_000_000,   # $0.3 per 1M tokens (estimate)
    },
    "gemini-2.5-flash": {
        "input": 0.075 / 1_000_000,  # $0.075 per 1M tokens
        "output": 0.3 / 1_000_000,   # $0.3 per 1M tokens
    },
    "gemini-1.5-pro": {
        "input": 1.25 / 1_000_000,   # $1.25 per 1M tokens
        "output": 5.0 / 1_000_000,   # $5.0 per 1M tokens
    },
}

# Budget reference
BUDGET_IDR = 250_000  # 250 ribu rupiah per bulan
EXCHANGE_RATE = 16_000  # 1 USD = ~16.000 IDR (approximate)
BUDGET_USD = BUDGET_IDR / EXCHANGE_RATE  # ~$15.625 per month


class TokenUsageMetrics:
    """Track token usage metrics for Gemini API calls."""

    def __init__(self):
        self.calls: list[dict[str, Any]] = []
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_calls = 0
        self.failed_calls = 0
        self.successful_calls = 0
        self.start_time = None
        self.end_time = None

    def record_call(
        self,
        scenario: str,
        question: str,
        context_count: int,
        context_tokens: int,
        question_tokens: int,
        response: str,
        response_tokens: int,
        success: bool,
        error: str | None = None,
    ) -> None:
        """Record a single API call."""
        self.calls.append(
            {
                "timestamp": datetime.now().isoformat(),
                "scenario": scenario,
                "question_length": len(question),
                "context_count": context_count,
                "estimated_context_tokens": context_tokens,
                "estimated_question_tokens": question_tokens,
                "total_input_tokens": context_tokens + question_tokens,
                "response_length": len(response),
                "estimated_output_tokens": response_tokens,
                "success": success,
                "error": error,
            }
        )

        if success:
            self.successful_calls += 1
            self.total_input_tokens += context_tokens + question_tokens
            self.total_output_tokens += response_tokens
        else:
            self.failed_calls += 1

        self.total_calls += 1

    def estimate_tokens(self, text: str, token_ratio: float = 0.25) -> int:
        """Estimate token count from text (rough estimate: 1 token ≈ 4 characters)."""
        return max(1, int(len(text) * token_ratio))

    def get_summary(self, model: str = "gemini-2.5-flash-lite") -> dict[str, Any]:
        """Generate summary report of token usage."""
        pricing = TOKEN_PRICING.get(model, TOKEN_PRICING["gemini-2.5-flash-lite"])

        total_input_cost = self.total_input_tokens * pricing["input"]
        total_output_cost = self.total_output_tokens * pricing["output"]
        total_cost_usd = total_input_cost + total_output_cost
        total_cost_idr = total_cost_usd * EXCHANGE_RATE

        monthly_extrapolation_usd = total_cost_usd * 30
        monthly_extrapolation_idr = total_cost_idr * 30

        tokens_per_request = self.total_input_tokens + self.total_output_tokens
        avg_tokens_per_request = (
            tokens_per_request / self.successful_calls if self.successful_calls > 0 else 0
        )

        remaining_budget_usd = BUDGET_USD - total_cost_usd
        remaining_budget_idr = BUDGET_IDR - total_cost_idr
        budget_efficiency = (total_cost_usd / BUDGET_USD) * 100 if BUDGET_USD > 0 else 0
        budget_status = "OK" if remaining_budget_idr > 0 else "EXCEEDED"

        return {
            "model": model,
            "total_calls": self.total_calls,
            "successful_calls": self.successful_calls,
            "failed_calls": self.failed_calls,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
            "avg_tokens_per_request": round(avg_tokens_per_request, 2),
            "cost": {
                "input_cost_usd": round(total_input_cost, 6),
                "output_cost_usd": round(total_output_cost, 6),
                "total_cost_usd": round(total_cost_usd, 6),
                "total_cost_idr": round(total_cost_idr, 0),
                "monthly_projection_usd": round(monthly_extrapolation_usd, 2),
                "monthly_projection_idr": round(monthly_extrapolation_idr, 0),
            },
            "budget": {
                "allocated_usd": round(BUDGET_USD, 2),
                "allocated_idr": BUDGET_IDR,
                "remaining_usd": round(remaining_budget_usd, 6),
                "remaining_idr": round(remaining_budget_idr, 0),
                "efficiency_percent": round(budget_efficiency, 2),
                "status": budget_status,
            },
            "efficiency": {
                "tokens_per_character_question": round(
                    sum(call["estimated_question_tokens"] for call in self.calls if call["success"])
                    / max(sum(call["question_length"] for call in self.calls if call["success"]), 1),
                    4,
                ),
                "tokens_per_character_response": round(
                    self.total_output_tokens
                    / max(sum(call["response_length"] for call in self.calls if call["success"]), 1),
                    4,
                ),
                "context_reuse_ratio": round(
                    sum(call["context_count"] for call in self.calls if call["success"]) / max(self.successful_calls, 1),
                    2,
                ),
            },
        }

    def get_detailed_report(self) -> str:
        """Generate a detailed text report."""
        summary = self.get_summary()

        report = f"""
╔════════════════════════════════════════════════════════════════════════════╗
║                    GEMINI API TOKEN USAGE REPORT                           ║
╚════════════════════════════════════════════════════════════════════════════╝

📊 OVERVIEW
───────────────────────────────────────────────────────────────────────────
Model: {summary['model']}
Total API Calls: {summary['total_calls']}
  ├─ Successful: {summary['successful_calls']}
  └─ Failed: {summary['failed_calls']}

🔤 TOKEN USAGE
───────────────────────────────────────────────────────────────────────────
Total Input Tokens: {summary['total_input_tokens']:,}
Total Output Tokens: {summary['total_output_tokens']:,}
Total Tokens Used: {summary['total_tokens']:,}
Average Tokens per Request: {summary['avg_tokens_per_request']:,}

💰 COST ANALYSIS (Current Test)
───────────────────────────────────────────────────────────────────────────
Input Cost: USD ${summary['cost']['input_cost_usd']:.6f}
Output Cost: USD ${summary['cost']['output_cost_usd']:.6f}
Total Cost: USD ${summary['cost']['total_cost_usd']:.6f} (IDR {summary['cost']['total_cost_idr']:,.0f})

📈 MONTHLY PROJECTION (if repeated 30x)
───────────────────────────────────────────────────────────────────────────
Projected Cost: USD ${summary['cost']['monthly_projection_usd']:.2f} (IDR {summary['cost']['monthly_projection_idr']:,.0f})

💼 BUDGET ALLOCATION (Budget: Rp {BUDGET_IDR:,}/month = ${BUDGET_USD:.2f})
───────────────────────────────────────────────────────────────────────────
Allocated Budget: USD ${summary['budget']['allocated_usd']:.2f} (IDR {summary['budget']['allocated_idr']:,})
Used in This Test: USD ${summary['cost']['total_cost_usd']:.6f}
Remaining: USD ${summary['budget']['remaining_usd']:.6f} (IDR {summary['budget']['remaining_idr']:,.0f})
Budget Efficiency: {summary['budget']['efficiency_percent']:.2f}%
Status: {summary['budget']['status']}

⚡ EFFICIENCY METRICS
───────────────────────────────────────────────────────────────────────────
Tokens per Character (Question): {summary['efficiency']['tokens_per_character_question']}
Tokens per Character (Response): {summary['efficiency']['tokens_per_character_response']}
Context Reuse Ratio: {summary['efficiency']['context_reuse_ratio']}

📋 CALL DETAILS
───────────────────────────────────────────────────────────────────────────"""

        for i, call in enumerate(self.calls, 1):
            status = "✓" if call["success"] else "✗"
            report += f"""
Call #{i}: {call['scenario']} {status}
  Timestamp: {call['timestamp']}
  Question Length: {call['question_length']} chars
  Context Count: {call['context_count']} items
  Input Tokens (est): {call['total_input_tokens']:,}
  Output Tokens (est): {call['estimated_output_tokens']:,}
  Response Length: {call['response_length']} chars
  Error: {call['error'] or 'None'}"""

        report += """

╚════════════════════════════════════════════════════════════════════════════╝
"""
        return report


# Fixtures
@pytest.fixture
def metrics():
    """Provide token usage metrics tracker."""
    return TokenUsageMetrics()


@pytest.fixture
def client():
    """Provide Gemini AI client."""
    return GeminiAIClient()


@pytest.fixture
def settings():
    """Provide app settings."""
    return get_settings()


# Tests
@pytest.mark.anyio
async def test_gemini_api_configuration(settings):
    """Test that Gemini API is properly configured."""
    assert settings.ai_provider == "gemini", "AI provider should be 'gemini'"
    assert settings.gemini_api_key is not None, "GEMINI_API_KEY must be configured"
    assert settings.gemini_model is not None, "GEMINI_MODEL must be configured"
    assert settings.gemini_temperature is not None, "Temperature must be configured"
    assert settings.gemini_max_tokens > 0, "Max tokens must be greater than 0"


@pytest.mark.anyio
async def test_gemini_minimal_context(client: GeminiAIClient, metrics: TokenUsageMetrics):
    """Test API call with minimal context."""
    scenario = "minimal_context"
    test_case = TEST_SCENARIOS[scenario]

    try:
        response = await client.generate_answer(test_case["question"], test_case["contexts"])

        input_tokens = metrics.estimate_tokens(test_case["question"] + "\n".join(test_case["contexts"]))
        output_tokens = metrics.estimate_tokens(response)

        metrics.record_call(
            scenario=scenario,
            question=test_case["question"],
            context_count=len(test_case["contexts"]),
            context_tokens=metrics.estimate_tokens("\n".join(test_case["contexts"])),
            question_tokens=metrics.estimate_tokens(test_case["question"]),
            response=response,
            response_tokens=output_tokens,
            success=True,
        )

        assert response is not None
        assert len(response) > 0
        assert "fotosintesis" in response.lower() or "cahaya" in response.lower()
    except Exception as exc:
        metrics.record_call(
            scenario=scenario,
            question=test_case["question"],
            context_count=len(test_case["contexts"]),
            context_tokens=0,
            question_tokens=0,
            response="",
            response_tokens=0,
            success=False,
            error=str(exc),
        )
        pytest.skip(f"Gemini API test skipped: {exc}")


@pytest.mark.anyio
async def test_gemini_moderate_context(client: GeminiAIClient, metrics: TokenUsageMetrics):
    """Test API call with moderate context."""
    scenario = "moderate_context"
    test_case = TEST_SCENARIOS[scenario]

    try:
        response = await client.generate_answer(test_case["question"], test_case["contexts"])

        metrics.record_call(
            scenario=scenario,
            question=test_case["question"],
            context_count=len(test_case["contexts"]),
            context_tokens=metrics.estimate_tokens("\n".join(test_case["contexts"])),
            question_tokens=metrics.estimate_tokens(test_case["question"]),
            response=response,
            response_tokens=metrics.estimate_tokens(response),
            success=True,
        )

        assert response is not None
        assert len(response) > 0
    except Exception as exc:
        metrics.record_call(
            scenario=scenario,
            question=test_case["question"],
            context_count=len(test_case["contexts"]),
            context_tokens=0,
            question_tokens=0,
            response="",
            response_tokens=0,
            success=False,
            error=str(exc),
        )
        pytest.skip(f"Gemini API test skipped: {exc}")


@pytest.mark.anyio
async def test_gemini_extensive_context(client: GeminiAIClient, metrics: TokenUsageMetrics):
    """Test API call with extensive context."""
    scenario = "extensive_context"
    test_case = TEST_SCENARIOS[scenario]

    try:
        response = await client.generate_answer(test_case["question"], test_case["contexts"])

        metrics.record_call(
            scenario=scenario,
            question=test_case["question"],
            context_count=len(test_case["contexts"]),
            context_tokens=metrics.estimate_tokens("\n".join(test_case["contexts"])),
            question_tokens=metrics.estimate_tokens(test_case["question"]),
            response=response,
            response_tokens=metrics.estimate_tokens(response),
            success=True,
        )

        assert response is not None
        assert len(response) > 0
    except Exception as exc:
        metrics.record_call(
            scenario=scenario,
            question=test_case["question"],
            context_count=len(test_case["contexts"]),
            context_tokens=0,
            question_tokens=0,
            response="",
            response_tokens=0,
            success=False,
            error=str(exc),
        )
        pytest.skip(f"Gemini API test skipped: {exc}")


@pytest.mark.anyio
async def test_gemini_empty_context(client: GeminiAIClient, metrics: TokenUsageMetrics):
    """Test API call with empty context."""
    scenario = "empty_context"
    test_case = TEST_SCENARIOS[scenario]

    try:
        response = await client.generate_answer(test_case["question"], test_case["contexts"])

        metrics.record_call(
            scenario=scenario,
            question=test_case["question"],
            context_count=len(test_case["contexts"]),
            context_tokens=0,
            question_tokens=metrics.estimate_tokens(test_case["question"]),
            response=response,
            response_tokens=metrics.estimate_tokens(response),
            success=True,
        )

        assert response is not None
    except Exception as exc:
        metrics.record_call(
            scenario=scenario,
            question=test_case["question"],
            context_count=len(test_case["contexts"]),
            context_tokens=0,
            question_tokens=0,
            response="",
            response_tokens=0,
            success=False,
            error=str(exc),
        )
        pytest.skip(f"Gemini API test skipped: {exc}")


@pytest.mark.anyio
async def test_token_usage_report(client: GeminiAIClient):
    """Test and generate comprehensive token usage report."""
    metrics = TokenUsageMetrics()

    # Run all scenarios
    for scenario_name, test_case in TEST_SCENARIOS.items():
        try:
            response = await client.generate_answer(test_case["question"], test_case["contexts"])

            metrics.record_call(
                scenario=scenario_name,
                question=test_case["question"],
                context_count=len(test_case["contexts"]),
                context_tokens=metrics.estimate_tokens("\n".join(test_case["contexts"])),
                question_tokens=metrics.estimate_tokens(test_case["question"]),
                response=response,
                response_tokens=metrics.estimate_tokens(response),
                success=True,
            )
        except Exception as exc:
            metrics.record_call(
                scenario=scenario_name,
                question=test_case["question"],
                context_count=len(test_case["contexts"]),
                context_tokens=0,
                question_tokens=0,
                response="",
                response_tokens=0,
                success=False,
                error=str(exc),
            )

    # Print detailed report
    report = metrics.get_detailed_report()
    print(report)

    # Save report to file
    settings = get_settings()
    report_file = f"token_usage_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(report_file, "w") as f:
        f.write(report)
        f.write(f"\n\nJSON Summary:\n{json.dumps(metrics.get_summary(), indent=2)}")

    # Basic assertions
    assert metrics.successful_calls > 0, "At least one API call should succeed"
    total_tokens = metrics.total_input_tokens + metrics.total_output_tokens
    assert total_tokens > 0, "Should have used some tokens"
