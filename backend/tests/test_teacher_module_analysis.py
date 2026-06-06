"""
Gemini API Token Usage Analysis: Teacher Module Upload & Processing

Menganalisis penggunaan token untuk role guru yang upload modul dengan estimasi
lengkap termasuk parsing, embedding, summarization, dan question generation.
"""
# ruff: noqa

import json
import asyncio
from datetime import datetime
from dataclasses import dataclass
from typing import Dict, List, Any

import pytest
from app.integrations.ai.client import GeminiAIClient


# ==============================================================================
# CONSTANTS & CONFIGURATION
# ==============================================================================

BUDGET_USD_MONTHLY = 15.62
BUDGET_IDR_MONTHLY = 250_000
EXCHANGE_RATE = 16_000

GEMINI_PRICING = {
    "gemini-3.1-flash": {
        "input": 0.075,      # per 1M tokens
        "output": 0.3,       # per 1M tokens
    }
}

# Teacher module scenarios
TEACHER_SCENARIOS = {
    "small_module": {
        "name": "Small Module (5 KB)",
        "size_kb": 5,
        "description": "Simple learning document",
        "content": "Basic introduction to topic: " + "Lorem ipsum dolor sit amet. " * 50,  # ~5KB
    },
    "medium_module": {
        "name": "Medium Module (20 KB)",
        "size_kb": 20,
        "description": "Textbook chapter",
        "content": "Comprehensive learning material: " + "Lorem ipsum dolor sit amet. " * 200,  # ~20KB
    },
    "large_module": {
        "name": "Large Module (100 KB)",
        "size_kb": 100,
        "description": "Full subject material",
        "content": "Complete subject guide: " + "Lorem ipsum dolor sit amet. " * 1000,  # ~100KB
    },
}

# Teacher operations that use Gemini API
TEACHER_OPERATIONS = {
    "parse_module": {
        "name": "Parse Module",
        "description": "Extract text and structure from uploaded file",
        "tokens_per_kb": 0.24 * 1024,  # 0.24 tokens per char, 1KB = 1024 chars
        "frequency_per_module": 1,
    },
    "generate_summary": {
        "name": "Generate Summary",
        "description": "Create 200-word summary of module",
        "input_ratio": 0.5,  # 50% of module size
        "output_tokens": 45,  # ~200 words average
        "frequency_per_module": 1,
    },
    "generate_quiz": {
        "name": "Generate Quiz",
        "description": "Create 10 MCQ questions from module",
        "input_ratio": 0.8,  # 80% of module size
        "output_tokens": 150,  # ~10 questions with options
        "frequency_per_module": 1,
    },
    "generate_learning_objectives": {
        "name": "Generate Learning Objectives",
        "description": "Create learning objectives from module",
        "input_ratio": 0.3,  # 30% of module size
        "output_tokens": 60,  # ~5-7 objectives
        "frequency_per_module": 1,
    },
}


@dataclass
class TokenMetrics:
    """Token usage metrics for teacher operations."""
    
    operation: str
    module_size_kb: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    
    def __post_init__(self):
        self.total_tokens = self.input_tokens + self.output_tokens


@dataclass
class TeacherLoadSimulation:
    """Simulate token usage for multiple teachers."""
    
    total_teachers: int
    modules_per_teacher_per_month: int
    module_distribution: Dict[str, float]  # small: 0.3, medium: 0.5, large: 0.2
    operations_per_module: List[str]  # ['parse_module', 'generate_summary', 'generate_quiz', ...]
    
    def calculate_module_tokens(self, module_name: str, operation_name: str) -> tuple[int, int]:
        """Calculate input and output tokens for operation."""
        scenario = TEACHER_SCENARIOS[module_name]
        operation = TEACHER_OPERATIONS[operation_name]
        
        module_size_kb = scenario["size_kb"]
        tokens_per_kb = 0.24 * 1024  # 0.24 tokens per char, 1KB = 1024 chars
        
        if operation_name == "parse_module":
            # Parsing: tokens = size * tokens_per_kb
            input_tokens = int(module_size_kb * operation["tokens_per_kb"])
            output_tokens = input_tokens  # Output ~same size as input (extracted text)
        else:
            # Other operations use input_ratio of module size
            input_tokens = int(module_size_kb * operation["input_ratio"] * tokens_per_kb)
            output_tokens = operation["output_tokens"]
        
        return input_tokens, output_tokens
    
    def estimate_daily_tokens(self) -> Dict[str, Any]:
        """Estimate daily token consumption for all teachers."""
        
        # Calculate monthly first
        monthly_input = 0
        monthly_output = 0
        operation_breakdown = {}
        
        for module_type, distribution_pct in self.module_distribution.items():
            modules_per_teacher = self.modules_per_teacher_per_month * distribution_pct
            
            for operation in self.operations_per_module:
                input_t, output_t = self.calculate_module_tokens(module_type, operation)
                
                # Total per all teachers per month
                total_input = (
                    int(self.total_teachers * modules_per_teacher * input_t)
                )
                total_output = (
                    int(self.total_teachers * modules_per_teacher * output_t)
                )
                
                monthly_input += total_input
                monthly_output += total_output
                
                key = f"{module_type}_{operation}"
                operation_breakdown[key] = {
                    "input": total_input,
                    "output": total_output,
                    "total": total_input + total_output,
                }
        
        # Convert to daily
        daily_input = monthly_input / 30
        daily_output = monthly_output / 30
        
        return {
            "total_teachers": self.total_teachers,
            "modules_per_teacher_per_month": self.modules_per_teacher_per_month,
            "total_modules_per_month": int(self.total_teachers * self.modules_per_teacher_per_month),
            "daily_input_tokens": int(daily_input),
            "daily_output_tokens": int(daily_output),
            "daily_total_tokens": int(daily_input + daily_output),
            "monthly_input_tokens": monthly_input,
            "monthly_output_tokens": monthly_output,
            "monthly_total_tokens": monthly_input + monthly_output,
            "operation_breakdown": operation_breakdown,
        }
    
    def project_monthly_metrics(self, daily_estimate: Dict[str, Any], 
                                pricing: Dict[str, float]) -> Dict[str, Any]:
        """Project monthly costs."""
        
        input_price = pricing.get("input", 0.075)
        output_price = pricing.get("output", 0.3)
        
        monthly_input_tokens = daily_estimate["monthly_input_tokens"]
        monthly_output_tokens = daily_estimate["monthly_output_tokens"]
        
        monthly_input_cost = (monthly_input_tokens / 1_000_000) * input_price
        monthly_output_cost = (monthly_output_tokens / 1_000_000) * output_price
        monthly_total_cost_usd = monthly_input_cost + monthly_output_cost
        monthly_total_cost_idr = monthly_total_cost_usd * EXCHANGE_RATE
        
        budget_percentage = (monthly_total_cost_usd / BUDGET_USD_MONTHLY) * 100
        
        return {
            "daily_estimates": daily_estimate,
            "monthly_costs": {
                "input_cost_usd": round(monthly_input_cost, 4),
                "output_cost_usd": round(monthly_output_cost, 4),
                "total_cost_usd": round(monthly_total_cost_usd, 4),
                "total_cost_idr": round(monthly_total_cost_idr, 0),
            },
            "budget_analysis": {
                "allocated_usd": BUDGET_USD_MONTHLY,
                "allocated_idr": BUDGET_IDR_MONTHLY,
                "used_percentage": round(budget_percentage, 2),
                "remaining_usd": round(BUDGET_USD_MONTHLY - monthly_total_cost_usd, 4),
                "remaining_idr": round(BUDGET_IDR_MONTHLY - monthly_total_cost_idr, 0),
                "status": "✅ SAFE" if monthly_total_cost_idr < BUDGET_IDR_MONTHLY else "⚠️ WARNING",
            },
        }


# ==============================================================================
# TEST CASES
# ==============================================================================

@pytest.mark.anyio
async def test_teacher_module_usage_scenarios():
    """Test token usage for different teacher module scenarios."""
    
    print("\n" + "=" * 80)
    print("👨‍🏫 TEACHER MODULE UPLOAD ANALYSIS")
    print("=" * 80)
    
    # Scenario 1: Small school with 5 teachers
    print("\n" + "─" * 80)
    print("SCENARIO 1: Small School (5 Teachers)")
    print("─" * 80)
    
    simulator_1 = TeacherLoadSimulation(
        total_teachers=5,
        modules_per_teacher_per_month=3,
        module_distribution={
            "small_module": 0.4,
            "medium_module": 0.5,
            "large_module": 0.1,
        },
        operations_per_module=[
            "parse_module",
            "generate_summary",
            "generate_quiz",
            "generate_learning_objectives",
        ],
    )
    
    daily_est_1 = simulator_1.estimate_daily_tokens()
    proj_1 = simulator_1.project_monthly_metrics(daily_est_1, GEMINI_PRICING["gemini-3.1-flash"])
    
    print(f"Total Teachers: {proj_1['daily_estimates']['total_teachers']}")
    print(f"Modules/Teacher/Month: {proj_1['daily_estimates']['modules_per_teacher_per_month']}")
    print(f"Total Modules/Month: {proj_1['daily_estimates']['total_modules_per_month']}")
    print(f"\nMonthly Tokens:")
    print(f"  Input:  {proj_1['daily_estimates']['monthly_input_tokens']:,}")
    print(f"  Output: {proj_1['daily_estimates']['monthly_output_tokens']:,}")
    print(f"  Total:  {proj_1['daily_estimates']['monthly_total_tokens']:,}")
    print(f"\nMonthly Cost:")
    print(f"  Input:  USD ${proj_1['monthly_costs']['input_cost_usd']:.4f}")
    print(f"  Output: USD ${proj_1['monthly_costs']['output_cost_usd']:.4f}")
    print(f"  Total:  USD ${proj_1['monthly_costs']['total_cost_usd']:.4f} (Rp {proj_1['monthly_costs']['total_cost_idr']:.0f})")
    print(f"\nBudget Status:")
    print(f"  Used: {proj_1['budget_analysis']['used_percentage']:.2f}%")
    print(f"  Status: {proj_1['budget_analysis']['status']}")
    
    # Scenario 2: Medium school with 15 teachers
    print("\n" + "─" * 80)
    print("SCENARIO 2: Medium School (15 Teachers)")
    print("─" * 80)
    
    simulator_2 = TeacherLoadSimulation(
        total_teachers=15,
        modules_per_teacher_per_month=3,
        module_distribution={
            "small_module": 0.4,
            "medium_module": 0.5,
            "large_module": 0.1,
        },
        operations_per_module=[
            "parse_module",
            "generate_summary",
            "generate_quiz",
            "generate_learning_objectives",
        ],
    )
    
    daily_est_2 = simulator_2.estimate_daily_tokens()
    proj_2 = simulator_2.project_monthly_metrics(daily_est_2, GEMINI_PRICING["gemini-3.1-flash"])
    
    print(f"Total Teachers: {proj_2['daily_estimates']['total_teachers']}")
    print(f"Modules/Teacher/Month: {proj_2['daily_estimates']['modules_per_teacher_per_month']}")
    print(f"Total Modules/Month: {proj_2['daily_estimates']['total_modules_per_month']}")
    print(f"\nMonthly Tokens:")
    print(f"  Input:  {proj_2['daily_estimates']['monthly_input_tokens']:,}")
    print(f"  Output: {proj_2['daily_estimates']['monthly_output_tokens']:,}")
    print(f"  Total:  {proj_2['daily_estimates']['monthly_total_tokens']:,}")
    print(f"\nMonthly Cost:")
    print(f"  Input:  USD ${proj_2['monthly_costs']['input_cost_usd']:.4f}")
    print(f"  Output: USD ${proj_2['monthly_costs']['output_cost_usd']:.4f}")
    print(f"  Total:  USD ${proj_2['monthly_costs']['total_cost_usd']:.4f} (Rp {proj_2['monthly_costs']['total_cost_idr']:.0f})")
    print(f"\nBudget Status:")
    print(f"  Used: {proj_2['budget_analysis']['used_percentage']:.2f}%")
    print(f"  Status: {proj_2['budget_analysis']['status']}")
    
    # Scenario 3: Large school with 30 teachers
    print("\n" + "─" * 80)
    print("SCENARIO 3: Large School (30 Teachers)")
    print("─" * 80)
    
    simulator_3 = TeacherLoadSimulation(
        total_teachers=30,
        modules_per_teacher_per_month=3,
        module_distribution={
            "small_module": 0.4,
            "medium_module": 0.5,
            "large_module": 0.1,
        },
        operations_per_module=[
            "parse_module",
            "generate_summary",
            "generate_quiz",
            "generate_learning_objectives",
        ],
    )
    
    daily_est_3 = simulator_3.estimate_daily_tokens()
    proj_3 = simulator_3.project_monthly_metrics(daily_est_3, GEMINI_PRICING["gemini-3.1-flash"])
    
    print(f"Total Teachers: {proj_3['daily_estimates']['total_teachers']}")
    print(f"Modules/Teacher/Month: {proj_3['daily_estimates']['modules_per_teacher_per_month']}")
    print(f"Total Modules/Month: {proj_3['daily_estimates']['total_modules_per_month']}")
    print(f"\nMonthly Tokens:")
    print(f"  Input:  {proj_3['daily_estimates']['monthly_input_tokens']:,}")
    print(f"  Output: {proj_3['daily_estimates']['monthly_output_tokens']:,}")
    print(f"  Total:  {proj_3['daily_estimates']['monthly_total_tokens']:,}")
    print(f"\nMonthly Cost:")
    print(f"  Input:  USD ${proj_3['monthly_costs']['input_cost_usd']:.4f}")
    print(f"  Output: USD ${proj_3['monthly_costs']['output_cost_usd']:.4f}")
    print(f"  Total:  USD ${proj_3['monthly_costs']['total_cost_usd']:.4f} (Rp {proj_3['monthly_costs']['total_cost_idr']:.0f})")
    print(f"\nBudget Status:")
    print(f"  Used: {proj_3['budget_analysis']['used_percentage']:.2f}%")
    print(f"  Status: {proj_3['budget_analysis']['status']}")
    
    # Combined analysis (140 students + teachers)
    print("\n" + "=" * 80)
    print("📊 COMBINED ANALYSIS: Students + Teachers")
    print("=" * 80)
    
    # Student cost (from previous analysis)
    student_cost_usd = 0.1629
    student_cost_idr = 2606
    
    # Teacher scenarios
    scenarios = [
        ("5 Teachers (Small School)", proj_1),
        ("15 Teachers (Medium School)", proj_2),
        ("30 Teachers (Large School)", proj_3),
    ]
    
    print("\nTeacher Usage | Student Usage | Combined Monthly | Budget % | Status")
    print("─" * 75)
    
    for name, teacher_proj in scenarios:
        teacher_cost = teacher_proj['monthly_costs']['total_cost_usd']
        teacher_cost_idr = teacher_proj['monthly_costs']['total_cost_idr']
        
        combined_usd = student_cost_usd + teacher_cost
        combined_idr = student_cost_idr + teacher_cost_idr
        budget_pct = (combined_idr / BUDGET_IDR_MONTHLY) * 100
        status = "✅ SAFE" if combined_idr < BUDGET_IDR_MONTHLY else "⚠️ WARNING"
        
        teacher_str = f"${teacher_cost:.4f}"
        print(f"{teacher_str:15} | $0.1629        | ${combined_usd:.4f} (Rp {combined_idr:.0f}) | {budget_pct:6.2f}% | {status}")
    
    print("\n" + "=" * 80)
    print("✅ ALL SCENARIOS ANALYZED SUCCESSFULLY")
    print("=" * 80)


@pytest.mark.anyio
async def test_teacher_module_optimization_recommendations():
    """Provide optimization recommendations for teacher usage."""
    
    print("\n" + "=" * 80)
    print("💡 TEACHER MODULE OPTIMIZATION RECOMMENDATIONS")
    print("=" * 80)
    
    recommendations = """
1. CACHING STRATEGY FOR TEACHER OPERATIONS
   • Cache module parsing results (reduce 90% of parsing tokens)
   • Potential Savings: 30-40% of total teacher tokens
   • TTL: 7 days (module unlikely to change frequently)

2. BATCH PROCESSING FOR QUIZ GENERATION
   • Process multiple modules in batch (5-10 at once)
   • Potential Savings: 15-20% through context reuse
   • Implementation: Queue system for off-peak processing

3. SELECTIVE MODULE PROCESSING
   • Process only "active" modules (currently used)
   • Don't process backup/archive modules
   • Potential Savings: 20-30% for inactive modules

4. SUMMARIZATION CACHING
   • Cache generated summaries per module version
   • Potential Savings: 15-20% of summarization tokens
   • Track version with content hash (MD5)

5. INCREMENTAL UPDATES
   • For module updates, diff-based processing
   • Only process changed sections
   • Potential Savings: 40-60% on module updates

TOTAL POTENTIAL OPTIMIZATION SAVINGS: 50-70% of teacher tokens
    """
    
    print(recommendations)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
