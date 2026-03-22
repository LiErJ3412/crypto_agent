from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any


CATEGORY_KEYWORDS = {
    "rsa": [
        "rsa",
        "broadcast",
        "modulus",
        "wiener",
        "rabin",
        "public exponent",
    ],
    "prng": [
        "lcg",
        "mersenne",
        "random",
        "seed",
        "mt-",
        "guess_game",
    ],
    "lattice": [
        "lattice",
        "lwe",
        "ntru",
        "coppersmith",
        "ring",
        "small root",
    ],
    "modular_eq": [
        "crt",
        "shamir",
        "knapsack",
        "discrete_log",
        "discrete log",
        "partial decrypt",
    ],
    "hash_oracle": [
        "md5",
        "sha",
        "hash",
        "crc32",
        "jwt",
        "sign",
        "oracle",
    ],
    "symmetric": [
        "aes",
        "des",
        "3des",
        "block",
        "xor",
        "pad(",
    ],
}


def _safe_read_text(path: Path) -> str:
    for encoding in ("utf-8", "gb18030", "latin-1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def _infer_category(text: str, path: Path) -> tuple[str, dict[str, int]]:
    haystack = f"{path.stem.lower()} {text.lower()}"
    scores = {
        category: sum(1 for keyword in keywords if keyword in haystack)
        for category, keywords in CATEGORY_KEYWORDS.items()
    }
    primary = max(scores.items(), key=lambda item: item[1])[0]
    if scores[primary] == 0:
        primary = "other"
    return primary, scores


def _readiness_label(metrics: dict[str, Any]) -> str:
    if metrics["is_empty"]:
        return "empty"
    if metrics["imports_secret"]:
        return "needs_secret_stub"
    if metrics["writes_output_file"] and not metrics["has_embedded_flag"]:
        return "generator_with_artifact"
    if metrics["has_embedded_flag"] and not metrics["uses_input"]:
        return "self_contained"
    if metrics["uses_input"]:
        return "interactive"
    return "manual_review"


def _source_role(metrics: dict[str, Any], text: str) -> str:
    lowered = text.lower()
    if metrics["imports_secret"]:
        return "challenge_source"
    if metrics["writes_output_file"] and metrics["uses_randomness"]:
        return "generator"
    if any(token in lowered for token in ["long_to_bytes", ".decode()", "iroot(", "inverse(", "print(flag", "print(flag)", "print(m)"]):
        return "solver_reference"
    if metrics["uses_input"]:
        return "interactive_service"
    return "unknown"


def _priority_score(primary_category: str, readiness: str, metrics: dict[str, Any]) -> int:
    score = 0
    readiness_weights = {
        "self_contained": 50,
        "generator_with_artifact": 40,
        "manual_review": 20,
        "interactive": 10,
        "needs_secret_stub": 5,
        "empty": 0,
    }
    category_weights = {
        "rsa": 15,
        "prng": 15,
        "modular_eq": 12,
        "lattice": 12,
        "hash_oracle": 10,
        "symmetric": 8,
        "other": 3,
    }
    score += readiness_weights.get(readiness, 0)
    score += category_weights.get(primary_category, 0)
    if metrics["writes_output_file"]:
        score += 8
    if not metrics["uses_input"]:
        score += 5
    if not metrics["uses_randomness"]:
        score += 3
    return score


def analyze_source_file(path: Path, corpus_root: Path) -> dict[str, Any]:
    text = _safe_read_text(path)
    lowered = text.lower()
    primary_category, category_scores = _infer_category(text, path)

    metrics = {
        "imports_secret": bool(re.search(r"\bfrom\s+secret\s+import\b|\bimport\s+secret\b", lowered)),
        "has_embedded_flag": bool(re.search(r"\bflag\s*=", lowered)),
        "writes_output_file": bool(re.search(r"open\s*\(\s*['\"][^'\"]+\.(txt|out|pem|json)", lowered)),
        "uses_input": "input(" in lowered,
        "uses_randomness": any(token in lowered for token in ["random", "getprime", "secrets", "urandom"]),
        "is_empty": len(text.strip()) == 0,
        "line_count": len(text.splitlines()),
    }
    readiness = _readiness_label(metrics)
    source_role = _source_role(metrics, text)
    priority_score = _priority_score(primary_category, readiness, metrics)

    return {
        "id": str(path.relative_to(corpus_root)).replace("\\", "/"),
        "competition": path.parent.name,
        "name": path.stem,
        "source_path": str(path),
        "extension": path.suffix.lower(),
        "primary_category": primary_category,
        "category_scores": category_scores,
        "source_role": source_role,
        "readiness": readiness,
        "priority_score": priority_score,
        "metrics": metrics,
    }


def catalog_source_corpus(corpus_root: str | Path) -> dict[str, Any]:
    root = Path(corpus_root).resolve()
    entries = []
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".py", ".sage", ".txt", ".java"}:
            entries.append(analyze_source_file(path, root))

    by_category = Counter(entry["primary_category"] for entry in entries)
    by_readiness = Counter(entry["readiness"] for entry in entries)
    by_competition = Counter(entry["competition"] for entry in entries)
    by_source_role = Counter(entry["source_role"] for entry in entries)
    ready_candidates = [
        entry["id"]
        for entry in entries
        if entry["readiness"] in {"self_contained", "generator_with_artifact"}
    ]
    normalization_queue = sorted(
        [
            {
                "id": entry["id"],
                "competition": entry["competition"],
                "name": entry["name"],
                "primary_category": entry["primary_category"],
                "source_role": entry["source_role"],
                "readiness": entry["readiness"],
                "priority_score": entry["priority_score"],
                "source_path": entry["source_path"],
            }
            for entry in entries
            if entry["readiness"] != "empty"
        ],
        key=lambda item: (-item["priority_score"], item["id"]),
    )
    template_seed_queue = sorted(
        [
            {
                "id": entry["id"],
                "competition": entry["competition"],
                "name": entry["name"],
                "primary_category": entry["primary_category"],
                "source_role": entry["source_role"],
                "priority_score": entry["priority_score"],
                "source_path": entry["source_path"],
            }
            for entry in entries
            if entry["source_role"] == "solver_reference"
        ],
        key=lambda item: (-item["priority_score"], item["id"]),
    )

    return {
        "corpus_root": str(root),
        "total_entries": len(entries),
        "by_category": dict(by_category),
        "by_readiness": dict(by_readiness),
        "by_competition": dict(by_competition),
        "by_source_role": dict(by_source_role),
        "ready_candidates": ready_candidates,
        "normalization_queue": normalization_queue,
        "template_seed_queue": template_seed_queue,
        "entries": entries,
    }
