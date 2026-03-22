from __future__ import annotations

from crypto_agent.classify.rule_based import classify_challenge_rule_based
from crypto_agent.classify.signals import extract_signals
from crypto_agent.models import Challenge, ClassificationResult


def classify_challenge(challenge: Challenge, backend: str = "rule_based") -> ClassificationResult:
    detected_signals = extract_signals(challenge)
    normalized_backend = backend.lower()

    if normalized_backend == "mock_llm":
        result = classify_challenge_rule_based(challenge, detected_signals, backend="mock_llm")
        result.evidence.append("mock_llm: using deterministic fallback until a real model client is wired in")
        return result

    return classify_challenge_rule_based(challenge, detected_signals, backend="rule_based")
