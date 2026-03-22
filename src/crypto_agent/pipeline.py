from __future__ import annotations

from pathlib import Path
from typing import Any

from crypto_agent.classify.service import classify_challenge
from crypto_agent.evaluate.benchmark import summarize_run_records
from crypto_agent.execute.runner import execute_solver
from crypto_agent.generate.scaffold import generate_solver
from crypto_agent.ingest.loader import load_challenge
from crypto_agent.models import RunRecord
from crypto_agent.plan.planner import build_plan
from crypto_agent.retrieve.templates import retrieve_templates
from crypto_agent.utils.io import read_json, utc_timestamp, write_json


def run_challenge(
    challenge_root: str | Path,
    config: dict[str, Any],
    project_root: str | Path,
) -> tuple[RunRecord, Path]:
    challenge = load_challenge(challenge_root)
    classification = classify_challenge(challenge, backend=config.get("classifier_backend", "rule_based"))
    template_library = Path(project_root, config["template_library_path"])
    templates = retrieve_templates(
        template_library,
        classification,
        max_templates_per_category=config.get("max_templates_per_category", 2),
    )
    plan = build_plan(challenge, classification, templates)
    solver_origin = "checked_in"
    generated_info: dict[str, str] = {"status": "not_needed"}
    solver_path = challenge.solver_path
    if solver_path is None or not Path(challenge.root, solver_path).exists():
        solver_path, generated_info = generate_solver(
            challenge,
            templates,
            Path(project_root, config["generated_solvers_dir"]),
        )
        challenge.solver_path = solver_path
        if solver_path is not None:
            solver_origin = "generated"
            plan.executor_target = solver_path
            plan.generated_artifacts.append(solver_path)
            plan.assumptions.append(
                f"Using generated solver derived from template {generated_info.get('template_name', 'unknown')}."
            )
        else:
            plan.assumptions.append("No runnable solver was available or generated.")
    execution = execute_solver(challenge, timeout_seconds=config["run_timeout_seconds"])
    timestamp = utc_timestamp()
    outputs_dir = Path(project_root, config["outputs_dir"])
    output_path = outputs_dir / "runs" / f"{challenge.name}_{timestamp}.json"
    record = RunRecord(
        challenge_id=challenge.id,
        challenge_name=challenge.name,
        challenge_root=challenge.root,
        classification=classification,
        templates=templates,
        plan=plan,
        execution=execution,
        expected_flag=challenge.expected_flag,
        matched_expected_flag=(execution.flag == challenge.expected_flag),
        timestamp_utc=timestamp,
        extra={
            "metadata_category": challenge.category,
            "solver_origin": solver_origin,
            "generated_solver": generated_info,
        },
    )
    write_json(output_path, record.to_dict())
    return record, output_path


def run_benchmark(
    benchmark_path: str | Path,
    config: dict[str, Any],
    project_root: str | Path,
) -> tuple[list[RunRecord], Path]:
    benchmark = read_json(Path(benchmark_path))
    records: list[RunRecord] = []
    for challenge_root in benchmark["challenge_roots"]:
        record, _ = run_challenge(Path(project_root, challenge_root), config, project_root)
        records.append(record)

    timestamp = utc_timestamp()
    summary = {
        "benchmark_name": benchmark["name"],
        "description": benchmark["description"],
        "summary": summarize_run_records(records),
        "runs": [record.to_dict() for record in records],
    }
    outputs_dir = Path(project_root, config["outputs_dir"])
    output_path = outputs_dir / "reports" / f"{benchmark['name']}_{timestamp}.json"
    write_json(output_path, summary)
    return records, output_path
