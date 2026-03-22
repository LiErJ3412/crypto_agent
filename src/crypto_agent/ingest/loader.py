from __future__ import annotations

from pathlib import Path

from crypto_agent.models import Challenge
from crypto_agent.utils.io import read_json


def load_challenge(challenge_root: str | Path) -> Challenge:
    root = Path(challenge_root).resolve()
    metadata = read_json(root / "metadata.json")
    statement_path = root / metadata["statement_path"]
    statement = statement_path.read_text(encoding="utf-8")
    return Challenge(
        id=metadata["id"],
        name=metadata["name"],
        category=metadata["category"],
        difficulty=metadata.get("difficulty", "unknown"),
        statement=statement,
        statement_path=str(statement_path),
        attachments=metadata.get("attachments", []),
        expected_flag=metadata["expected_flag"],
        solver_path=metadata.get("solver_path"),
        generator_template=metadata.get("generator_template"),
        signals=metadata.get("signals", {}),
        notes=metadata.get("notes", ""),
        root=str(root),
    )
