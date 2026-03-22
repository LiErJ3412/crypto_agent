from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from crypto_agent.ingest.source_catalog import catalog_source_corpus
from crypto_agent.utils.io import write_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Catalog raw source files in the domestic crypto corpus.")
    parser.add_argument(
        "--corpus",
        default=str(PROJECT_ROOT / "ctfcrypto国内_small"),
        help="Path to the raw domestic crypto corpus.",
    )
    parser.add_argument(
        "--output",
        default=str(PROJECT_ROOT / "data" / "processed" / "domestic_small_catalog.json"),
        help="Path to the output catalog JSON.",
    )
    parser.add_argument(
        "--queue-output",
        default=str(PROJECT_ROOT / "data" / "processed" / "domestic_small_normalization_queue.json"),
        help="Path to the output normalization queue JSON.",
    )
    parser.add_argument(
        "--template-queue-output",
        default=str(PROJECT_ROOT / "data" / "processed" / "domestic_small_template_seed_queue.json"),
        help="Path to the output template-seed queue JSON.",
    )
    args = parser.parse_args()

    catalog = catalog_source_corpus(args.corpus)
    write_json(Path(args.output), catalog)
    write_json(Path(args.queue_output), catalog["normalization_queue"])
    write_json(Path(args.template_queue_output), catalog["template_seed_queue"])

    print(f"entries: {catalog['total_entries']}")
    print(f"catalog: {args.output}")
    print(f"queue: {args.queue_output}")
    print(f"template_queue: {args.template_queue_output}")
    print(f"ready_candidates: {len(catalog['ready_candidates'])}")
    print("by_readiness:")
    for key, value in sorted(catalog["by_readiness"].items()):
        print(f"  - {key}: {value}")
    print("by_source_role:")
    for key, value in sorted(catalog["by_source_role"].items()):
        print(f"  - {key}: {value}")
    print("top_queue:")
    for item in catalog["normalization_queue"][:10]:
        print(
            f"  - {item['id']} | {item['primary_category']} | {item['source_role']} | "
            f"{item['readiness']} | score={item['priority_score']}"
        )
    print("top_template_queue:")
    for item in catalog["template_seed_queue"][:10]:
        print(
            f"  - {item['id']} | {item['primary_category']} | "
            f"{item['source_role']} | score={item['priority_score']}"
        )


if __name__ == "__main__":
    main()
