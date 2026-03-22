from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from crypto_agent.evaluate.benchmark import summarize_run_records
from crypto_agent.models import RunRecord
from crypto_agent.utils.io import read_json, write_json


def main() -> None:
    run_dir = PROJECT_ROOT / "outputs" / "runs"
    run_files = sorted(run_dir.glob("*.json"))
    if not run_files:
        print("No run logs found in outputs/runs.")
        return

    records = [RunRecord.from_dict(read_json(path)) for path in run_files]
    summary = summarize_run_records(records)
    output_path = PROJECT_ROOT / "outputs" / "reports" / "latest_runs_summary.json"
    write_json(output_path, {"summary": summary, "run_files": [str(path) for path in run_files]})

    print(f"runs: {len(run_files)}")
    print(f"solved: {summary['solved']}")
    print(f"report: {output_path}")


if __name__ == "__main__":
    main()
