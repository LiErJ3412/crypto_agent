from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from crypto_agent.pipeline import run_benchmark
from crypto_agent.utils.io import read_json


def _format_counts(title: str, counts: dict[str, int]) -> list[str]:
    lines = [title]
    for key, value in sorted(counts.items()):
        lines.append(f"  - {key}: {value}")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the baseline agent on a benchmark.")
    parser.add_argument(
        "--benchmark",
        default=str(PROJECT_ROOT / "data" / "benchmark" / "sample_benchmark.json"),
        help="Path to the benchmark JSON file.",
    )
    parser.add_argument(
        "--config",
        default=str(PROJECT_ROOT / "configs" / "default.json"),
        help="Path to the runtime config JSON.",
    )
    args = parser.parse_args()

    config = read_json(Path(args.config))
    records, output_path = run_benchmark(args.benchmark, config, PROJECT_ROOT)
    solved = sum(1 for record in records if record.matched_expected_flag)
    by_category: dict[str, int] = {}
    by_solver_origin: dict[str, int] = {}
    for record in records:
        by_category[record.plan.primary_category] = by_category.get(record.plan.primary_category, 0) + 1
        origin = record.extra.get("solver_origin", "unknown")
        by_solver_origin[origin] = by_solver_origin.get(origin, 0) + 1

    print(f"benchmark_runs: {len(records)}")
    print(f"solved: {solved}")
    print(f"solve_rate: {solved / len(records):.4f}" if records else "solve_rate: 0.0000")
    for line in _format_counts("by_category:", by_category):
        print(line)
    for line in _format_counts("by_solver_origin:", by_solver_origin):
        print(line)
    print(f"report: {output_path}")


if __name__ == "__main__":
    main()
