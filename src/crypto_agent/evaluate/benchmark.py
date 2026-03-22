from __future__ import annotations

from collections import Counter
from typing import Any

from crypto_agent.models import RunRecord


def summarize_run_records(run_records: list[RunRecord]) -> dict[str, Any]:
    total = len(run_records)
    solved = sum(1 for record in run_records if record.matched_expected_flag)
    by_category = Counter(record.plan.primary_category for record in run_records)
    solved_by_category = Counter(
        record.plan.primary_category for record in run_records if record.matched_expected_flag
    )
    by_solver_origin = Counter(record.extra.get("solver_origin", "unknown") for record in run_records)
    solved_by_solver_origin = Counter(
        record.extra.get("solver_origin", "unknown")
        for record in run_records
        if record.matched_expected_flag
    )
    return {
        "total": total,
        "solved": solved,
        "solve_rate": round((solved / total) if total else 0.0, 4),
        "by_category": dict(by_category),
        "solved_by_category": dict(solved_by_category),
        "by_solver_origin": dict(by_solver_origin),
        "solved_by_solver_origin": dict(solved_by_solver_origin),
    }
