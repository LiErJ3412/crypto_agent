from __future__ import annotations

from crypto_agent.models import Challenge, ClassificationResult


CATEGORY_RULES = {
    "rsa": [
        ("mentions_rsa", 0.45, "metadata signal mentions_rsa"),
        ("mentions_common_modulus", 0.35, "metadata signal mentions_common_modulus"),
        ("has_two_exponents", 0.20, "metadata signal has_two_exponents"),
    ],
    "prng": [
        ("mentions_prng", 0.45, "metadata signal mentions_prng"),
        ("mentions_lcg", 0.35, "metadata signal mentions_lcg"),
        ("recover_next_output", 0.20, "metadata signal recover_next_output"),
    ],
    "modular_eq": [
        ("mentions_crt", 0.40, "metadata signal mentions_crt"),
        ("has_multiple_moduli", 0.35, "metadata signal has_multiple_moduli"),
        ("pairwise_coprime_moduli", 0.25, "metadata signal pairwise_coprime_moduli"),
    ],
    "hash_oracle": [
        ("mentions_oracle", 0.5, "metadata signal mentions_oracle"),
        ("mentions_hash", 0.3, "metadata signal mentions_hash"),
        ("length_extension", 0.2, "metadata signal length_extension"),
    ],
    "lattice": [
        ("mentions_lattice", 0.6, "metadata signal mentions_lattice"),
        ("partial_leak", 0.4, "metadata signal partial_leak"),
    ],
}


def classify_challenge_rule_based(
    challenge: Challenge,
    detected_signals: dict[str, object],
    backend: str = "rule_based",
) -> ClassificationResult:
    statement = challenge.statement.lower()
    keyword_hits = detected_signals["keyword_hits"]
    congruence_count = int(detected_signals["congruence_count"])
    large_integer_count = int(detected_signals["large_integer_count"])
    scores: dict[str, float] = {}
    evidence: list[str] = []

    for category, rules in CATEGORY_RULES.items():
        score = 0.0
        for signal, weight, note in rules:
            if challenge.signals.get(signal):
                score += weight
                evidence.append(f"{category}: {note}")

        hits = keyword_hits.get(category, [])
        if hits:
            score += min(0.2, 0.05 * len(hits))
            evidence.append(f"{category}: keyword hits {hits}")

        if category == "rsa" and large_integer_count >= 3:
            score += 0.08
            evidence.append("rsa: multiple large integers detected")
        if category == "prng" and ("lcg" in statement or "linear congruential" in statement):
            score += 0.1
            evidence.append("prng: statement contains LCG hint")
        if category == "modular_eq" and congruence_count >= 2:
            score += 0.15
            evidence.append("modular_eq: multiple congruence patterns detected")

        scores[category] = round(min(score, 0.99), 2)

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    top_k = [{"category": category, "confidence": score} for category, score in ranked[:3] if score > 0]
    if not top_k:
        top_k = [{"category": challenge.category, "confidence": 0.3}]
        evidence.append("fallback: no rules triggered, using metadata category")

    return ClassificationResult(
        backend=backend,
        detected_signals=detected_signals,
        top_k=top_k,
        evidence=evidence,
    )
