from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Challenge:
    id: str
    name: str
    category: str
    difficulty: str
    statement: str
    statement_path: str
    attachments: list[str]
    expected_flag: str
    solver_path: str | None
    generator_template: str | None
    signals: dict[str, Any]
    notes: str
    root: str


@dataclass
class ClassificationResult:
    backend: str
    detected_signals: dict[str, Any]
    top_k: list[dict[str, Any]]
    evidence: list[str]


@dataclass
class TemplateRecord:
    category: str
    name: str
    score: float
    matched_clues: list[str]
    applicability: str
    signals: list[str]
    tools: list[str]
    script_outline: str
    failure_modes: list[str]


@dataclass
class PlanRecord:
    primary_category: str
    candidate_categories: list[str]
    template_names: list[str]
    hypotheses: list[str]
    assumptions: list[str]
    checks: list[str]
    fallback_paths: list[str]
    generated_artifacts: list[str]
    executor_target: str
    success_condition: str


@dataclass
class ExecutionResult:
    return_code: int
    stdout: str
    stderr: str
    flag: str | None
    success: bool
    duration_seconds: float
    command: list[str]


@dataclass
class RunRecord:
    challenge_id: str
    challenge_name: str
    challenge_root: str
    classification: ClassificationResult
    templates: list[TemplateRecord]
    plan: PlanRecord
    execution: ExecutionResult
    expected_flag: str
    matched_expected_flag: bool
    timestamp_utc: str
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "RunRecord":
        classification_payload = payload["classification"]
        template_payloads = payload["templates"]
        plan_payload = payload["plan"]
        return cls(
            challenge_id=payload["challenge_id"],
            challenge_name=payload["challenge_name"],
            challenge_root=payload["challenge_root"],
            classification=ClassificationResult(
                backend=classification_payload.get("backend", "legacy"),
                detected_signals=classification_payload.get("detected_signals", {}),
                top_k=classification_payload["top_k"],
                evidence=classification_payload["evidence"],
            ),
            templates=[
                TemplateRecord(
                    category=item.get("category", "unknown"),
                    name=item["name"],
                    score=item.get("score", 0.0),
                    matched_clues=item.get("matched_clues", []),
                    applicability=item["applicability"],
                    signals=item["signals"],
                    tools=item["tools"],
                    script_outline=item["script_outline"],
                    failure_modes=item["failure_modes"],
                )
                for item in template_payloads
            ],
            plan=PlanRecord(
                primary_category=plan_payload["primary_category"],
                candidate_categories=plan_payload["candidate_categories"],
                template_names=plan_payload["template_names"],
                hypotheses=plan_payload.get("hypotheses", []),
                assumptions=plan_payload["assumptions"],
                checks=plan_payload["checks"],
                fallback_paths=plan_payload.get("fallback_paths", []),
                generated_artifacts=plan_payload.get("generated_artifacts", []),
                executor_target=plan_payload["executor_target"],
                success_condition=plan_payload["success_condition"],
            ),
            execution=ExecutionResult(**payload["execution"]),
            expected_flag=payload["expected_flag"],
            matched_expected_flag=payload["matched_expected_flag"],
            timestamp_utc=payload["timestamp_utc"],
            extra=payload.get("extra", {}),
        )
