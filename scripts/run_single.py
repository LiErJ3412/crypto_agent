from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from crypto_agent.pipeline import run_challenge
from crypto_agent.utils.io import read_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the baseline agent on one challenge.")
    parser.add_argument("--challenge", required=True, help="Path to the challenge directory.")
    parser.add_argument(
        "--config",
        default=str(PROJECT_ROOT / "configs" / "default.json"),
        help="Path to the runtime config JSON.",
    )
    args = parser.parse_args()

    config = read_json(Path(args.config))
    record, output_path = run_challenge(args.challenge, config, PROJECT_ROOT)

    print(f"challenge: {record.challenge_name}")
    print(f"classified_as: {record.plan.primary_category}")
    print(f"solver_origin: {record.extra.get('solver_origin')}")
    print(f"flag: {record.execution.flag}")
    print(f"expected: {record.expected_flag}")
    print(f"matched: {record.matched_expected_flag}")
    print(f"log: {output_path}")


if __name__ == "__main__":
    main()
