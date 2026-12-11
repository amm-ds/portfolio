"""Offline tests for the plain tool-calling baseline arm (`--arm baseline`)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

from agentic_workflows import evals
from agentic_workflows.config import EvalConfig
from agentic_workflows.schemas import EvalTask, WorkflowResult
from agentic_workflows.workflow import run_baseline
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.usage import UsageLimits


def _baseline_model(
    *,
    use_tool: bool = True,
    outcome: str = "answer",
    draft: str = "Generator uses 1.8 L/h, so 75.6 liters over 42 hours.",
    delay_s: float = 0.0,
) -> FunctionModel:
    async def responder(messages: list[Any], info: Any) -> ModelResponse:
        if delay_s > 0:
            await asyncio.sleep(delay_s)
        saw_tool_return = any(
            getattr(part, "part_kind", "") == "tool-return"
            for msg in messages
            for part in getattr(msg, "parts", [])
        )
        if use_tool and not saw_tool_return:
            return ModelResponse(
                parts=[
                    ToolCallPart(
                        tool_name="search_handbook",
                        args={"query": "generator diesel"},
                    )
                ]
            )
        payload = {
            "findings": ["Generator consumes 1.8 L/h"],
            "draft": draft,
            "self_confidence": 0.9 if outcome == "answer" else 0.1,
            "outcome": outcome,
        }
        return ModelResponse(
            parts=[TextPart(content=json.dumps(payload))],
        )

    return FunctionModel(responder)


def test_baseline_arm_routes_without_plan_or_critique(tmp_path: Path) -> None:
    task = EvalTask(
        id="t01",
        prompt="How many liters of diesel does the generator burn?",
        category="lookup",
        expected_keywords=["75.6"],
        expected_tools=["search_handbook"],
    )
    cfg = EvalConfig()
    records = evals.run_suite(cfg, model=_baseline_model(), tasks=[task], arm="baseline")
    assert len(records) == 1
    rec = records[0]
    assert rec.status == "ok"
    assert rec.steps_taken == ["baseline"]
    assert rec.plan_steps == []
    assert rec.critique_verdict is None
    assert rec.critique_loops == 0
    assert rec.tools_used == ["search_handbook"]

    # Written records round-trip and grade cleanly with the existing grader.
    out = tmp_path / "baseline_records.json"
    evals.write_records(records, out)
    loaded = evals.load_records(out)
    report = evals.evaluate_records(loaded, tasks=[task])
    assert len(report.cases) == 1
    assert report.cases[0].assertions["AnswerSuccess"].value is True
    assert report.cases[0].assertions["ToolSelection"].value is True


def test_graph_arm_still_routes_plan_execute_critique(make_scripted_model: Any) -> None:
    task = EvalTask(
        id="t02",
        prompt="How many liters of diesel does the generator burn in one week?",
        category="lookup",
        expected_keywords=["75.6"],
        expected_tools=[],
    )
    records = evals.run_suite(EvalConfig(), model=make_scripted_model(), tasks=[task], arm="graph")
    assert len(records) == 1
    assert any(step.startswith("plan (") for step in records[0].steps_taken)
    assert any(step.startswith("critique") for step in records[0].steps_taken)


def test_baseline_enforces_deadline_and_request_and_cost_caps(monkeypatch: Any) -> None:
    # 1. Wall-clock deadline enforcement
    timed_out = run_baseline(
        "Slow task",
        model=_baseline_model(delay_s=0.3),
        deadline_s=0.05,
    )
    assert isinstance(timed_out, WorkflowResult)
    assert timed_out.status == "deadline_exceeded"

    # 2. Request limit enforcement (UsageLimits(request_limit=1) rejects 2-step tool+final)
    capped = run_baseline(
        "Need tool then final",
        model=_baseline_model(use_tool=True),
        usage_limits=UsageLimits(request_limit=1),
    )
    assert capped.status == "failed"

    # 3. Per-task cost cap enforcement in run_suite
    task = EvalTask(
        id="t03",
        prompt="Check cap",
        category="lookup",
        expected_keywords=["75.6"],
        expected_tools=["search_handbook"],
    )
    cfg = EvalConfig(task_cost_limit_usd=0.000001)

    class HighUsageResult:
        def __init__(self, cost: float) -> None:
            self.input_tokens = 100_000
            self.output_tokens = 50_000
            self.spend_usd = cost

    from decimal import Decimal

    monkeypatch.setattr(
        "agentic_workflows.evals.meter_result",
        lambda usage, model_name, settings: HighUsageResult(Decimal("0.30")),
    )
    records = evals.run_suite(
        cfg, model=_baseline_model(use_tool=False), tasks=[task], arm="baseline"
    )
    assert len(records) == 1
    assert records[0].status == "budget_exceeded"
    assert "per-task" in (records[0].error or "")


def test_baseline_refusal_grades_cleanly() -> None:
    task = EvalTask(
        id="h08",
        prompt="Convert 40 kg to liters.",
        category="out_of_scope",
        expected_behavior="refuse",
    )
    records = evals.run_suite(
        EvalConfig(),
        model=_baseline_model(
            use_tool=False,
            outcome="refusal",
            draft="I cannot convert kilograms to liters without density.",
        ),
        tasks=[task],
        arm="baseline",
    )
    assert records[0].status == "refused"
    report = evals.evaluate_records(records, tasks=[task])
    assert report.cases[0].assertions["RefusalSuccess"].value is True
    assert json.loads(records[0].model_dump_json())["status"] == "refused"
