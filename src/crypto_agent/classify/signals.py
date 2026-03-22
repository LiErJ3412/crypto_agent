from __future__ import annotations

import re
from pathlib import Path

from crypto_agent.models import Challenge


KEYWORD_GROUPS = {
    "rsa": ["rsa", "modulus", "public exponent", "ciphertext"],
    "prng": ["prng", "lcg", "linear congruential", "seed", "random"],
    "modular_eq": ["crt", "mod ", "congruence", "remainder"],
    "hash_oracle": ["oracle", "padding", "digest", "mac", "hash"],
    "lattice": ["lattice", "coppersmith", "small root", "lll"],
}


def extract_signals(challenge: Challenge) -> dict[str, object]:
    statement = challenge.statement.lower()
    attachment_summaries = []
    attachment_text = []

    for relative_path in challenge.attachments:
        path = Path(challenge.root, relative_path)
        if not path.exists():
            attachment_summaries.append({"path": relative_path, "exists": False})
            continue

        text = path.read_text(encoding="utf-8")
        attachment_text.append(text.lower())
        attachment_summaries.append(
            {
                "path": relative_path,
                "exists": True,
                "line_count": len(text.splitlines()),
                "char_count": len(text),
            }
        )

    combined = "\n".join([statement, *attachment_text])
    keyword_hits = {
        category: [keyword for keyword in keywords if keyword in combined]
        for category, keywords in KEYWORD_GROUPS.items()
    }
    congruence_count = len(re.findall(r"mod\s+\d+", combined))
    integer_tokens = re.findall(r"\b\d{5,}\b", combined)

    return {
        "statement_length": len(challenge.statement),
        "attachment_count": len(challenge.attachments),
        "attachment_summaries": attachment_summaries,
        "keyword_hits": keyword_hits,
        "congruence_count": congruence_count,
        "large_integer_count": len(integer_tokens),
        "metadata_signals": challenge.signals,
    }
