from __future__ import annotations

from pathlib import Path

from crypto_agent.models import ClassificationResult, TemplateRecord
from crypto_agent.utils.io import read_json


def retrieve_templates(
    library_path: str | Path,
    classification: ClassificationResult,
    max_templates_per_category: int = 2,
) -> list[TemplateRecord]:
    library = read_json(Path(library_path))
    results: list[TemplateRecord] = []
    keyword_hits = classification.detected_signals.get("keyword_hits", {})
    for entry in classification.top_k:
        candidates = []
        for template in library.get(entry["category"], []):
            matched_clues = [
                signal for signal in template["signals"] if any(hit in signal.lower() for hit in keyword_hits.get(entry["category"], []))
            ]
            score = round(min(0.99, entry["confidence"] + (0.05 * len(matched_clues))), 2)
            candidates.append(
                TemplateRecord(
                    category=entry["category"],
                    name=template["name"],
                    score=score,
                    matched_clues=matched_clues,
                    applicability=template["applicability"],
                    signals=template["signals"],
                    tools=template["tools"],
                    script_outline=template["script_outline"],
                    failure_modes=template["failure_modes"],
                )
            )
        candidates.sort(key=lambda item: item.score, reverse=True)
        for template_record in candidates[:max_templates_per_category]:
            results.append(
                template_record
            )
    return results
