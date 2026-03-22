from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from crypto_agent.classify.service import classify_challenge
from crypto_agent.generate.scaffold import choose_generation_template
from crypto_agent.ingest.loader import load_challenge
from crypto_agent.plan.planner import build_plan
from crypto_agent.retrieve.templates import retrieve_templates
from crypto_agent.utils.io import read_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect challenge normalization, classification, and planning.")
    parser.add_argument("--challenge", required=True, help="Path to the challenge directory.")
    parser.add_argument(
        "--config",
        default=str(PROJECT_ROOT / "configs" / "default.json"),
        help="Path to the runtime config JSON.",
    )
    args = parser.parse_args()

    config = read_json(Path(args.config))
    challenge = load_challenge(args.challenge)
    classification = classify_challenge(challenge, backend=config.get("classifier_backend", "rule_based"))
    templates = retrieve_templates(
        PROJECT_ROOT / config["template_library_path"],
        classification,
        max_templates_per_category=config.get("max_templates_per_category", 2),
    )
    plan = build_plan(challenge, classification, templates)

    print(f"challenge: {challenge.name}")
    print(f"classifier_backend: {classification.backend}")
    print("top_categories:")
    for entry in classification.top_k:
        print(f"  - {entry['category']}: {entry['confidence']}")
    print("keyword_hits:")
    for category, hits in classification.detected_signals["keyword_hits"].items():
        if hits:
            print(f"  - {category}: {', '.join(hits)}")
    print("templates:")
    for template in templates:
        matched = ", ".join(template.matched_clues) if template.matched_clues else "none"
        print(f"  - {template.category}/{template.name}: score={template.score}, matched={matched}")
    print(f"generation_candidate: {choose_generation_template(challenge, templates)}")
    print("plan_hypotheses:")
    for item in plan.hypotheses:
        print(f"  - {item}")


if __name__ == "__main__":
    main()
