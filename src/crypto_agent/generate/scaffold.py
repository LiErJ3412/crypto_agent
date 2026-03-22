from __future__ import annotations

from pathlib import Path

from crypto_agent.models import Challenge, TemplateRecord


def _normalize_attachment_path(relative_path: str) -> str:
    return relative_path.replace("\\", "/")


def _pick_attachment(challenge: Challenge, preferred_names: list[str], fallback: str) -> str:
    normalized = [_normalize_attachment_path(item) for item in challenge.attachments]
    for preferred in preferred_names:
        if preferred in normalized:
            return preferred
    if normalized:
        return normalized[0]
    return fallback


def _parse_key_value_file() -> str:
    return """def parse_values(path: str) -> dict[str, object]:
    import ast
    from pathlib import Path

    values: dict[str, object] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        raw = value.strip()
        if raw.startswith("[") or raw.startswith("(") or raw.startswith("{"):
            values[key.strip()] = ast.literal_eval(raw)
            continue
        try:
            values[key.strip()] = int(raw, 0)
            continue
        except ValueError:
            pass
        values[key.strip()] = raw.strip("'\\\"")
    return values
"""


def _integer_root_script(challenge: Challenge) -> str:
    attachment_path = _pick_attachment(
        challenge,
        ["attachments/output.txt", "attachments/out.txt"],
        "attachments/output.txt",
    )
    return (
        "from pathlib import Path\n\n"
        + _parse_key_value_file()
        + f"""

def integer_nth_root(value: int, degree: int) -> int:
    if value < 0:
        raise ValueError("value must be non-negative")
    if degree <= 0:
        raise ValueError("degree must be positive")
    if value in (0, 1) or degree == 1:
        return value

    lo, hi = 0, 1
    while hi ** degree <= value:
        hi *= 2

    while lo + 1 < hi:
        mid = (lo + hi) // 2
        power = mid ** degree
        if power == value:
            return mid
        if power < value:
            lo = mid
        else:
            hi = mid

    if hi ** degree == value:
        return hi
    if lo ** degree == value:
        return lo
    raise ValueError("value is not a perfect power")


def main() -> None:
    values = parse_values("{attachment_path}")
    if "c" not in values:
        raise ValueError("{attachment_path} must contain c = ...")

    degree = int(values.get("e", 3))
    root = integer_nth_root(int(values["c"]), degree)
    if root ** degree != int(values["c"]):
        raise ValueError("ciphertext is not an exact integer power")

    raw = root.to_bytes((root.bit_length() + 7) // 8, "big")
    try:
        print(raw.decode("utf-8"))
    except UnicodeDecodeError:
        print(raw.decode("latin-1"))


if __name__ == "__main__":
    main()
"""
    )


def _broadcast_attack_script(challenge: Challenge) -> str:
    attachment_path = _pick_attachment(
        challenge,
        ["attachments/output.txt", "attachments/out.txt"],
        "attachments/output.txt",
    )
    return (
        "from pathlib import Path\n\n"
        + _parse_key_value_file()
        + f"""

def egcd(a: int, b: int) -> tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def mod_inverse(a: int, m: int) -> int:
    g, x, _ = egcd(a, m)
    if g != 1:
        raise ValueError("Inverse does not exist.")
    return x % m


def crt(remainders: list[int], moduli: list[int]) -> int:
    total = 1
    for modulus in moduli:
        total *= modulus

    result = 0
    for remainder, modulus in zip(remainders, moduli):
        partial = total // modulus
        result += remainder * partial * mod_inverse(partial, modulus)
    return result % total


def integer_nth_root(value: int, degree: int) -> int:
    if value < 0:
        raise ValueError("value must be non-negative")
    if degree <= 0:
        raise ValueError("degree must be positive")
    if value in (0, 1) or degree == 1:
        return value

    lo, hi = 0, 1
    while hi ** degree <= value:
        hi *= 2

    while lo + 1 < hi:
        mid = (lo + hi) // 2
        power = mid ** degree
        if power == value:
            return mid
        if power < value:
            lo = mid
        else:
            hi = mid

    if hi ** degree == value:
        return hi
    if lo ** degree == value:
        return lo
    raise ValueError("value is not a perfect power")


def main() -> None:
    values = parse_values("{attachment_path}")
    moduli = values.get("ns") or values.get("moduli")
    ciphertexts = values.get("cs") or values.get("ciphertexts")
    degree = int(values.get("e", 3))
    if not isinstance(moduli, list) or not isinstance(ciphertexts, list):
        raise ValueError("{attachment_path} must contain ns/cs list assignments")
    if len(moduli) != len(ciphertexts):
        raise ValueError("ns and cs must have the same length")

    combined = crt([int(item) for item in ciphertexts], [int(item) for item in moduli])
    root = integer_nth_root(combined, degree)
    if root ** degree != combined:
        raise ValueError("combined ciphertext is not an exact power")

    raw = root.to_bytes((root.bit_length() + 7) // 8, "big")
    try:
        print(raw.decode("utf-8"))
    except UnicodeDecodeError:
        print(raw.decode("latin-1"))


if __name__ == "__main__":
    main()
"""
    )


def _common_modulus_script(challenge: Challenge) -> str:
    attachment_path = _pick_attachment(
        challenge,
        ["attachments/output.txt", "attachments/out.txt"],
        "attachments/output.txt",
    )
    return (
        "from pathlib import Path\n\n"
        + _parse_key_value_file()
        + f"""

def egcd(a: int, b: int) -> tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def mod_pow(base: int, exp: int, mod: int) -> int:
    if exp < 0:
        return pow(pow(base, -1, mod), -exp, mod)
    return pow(base, exp, mod)


def main() -> None:
    data = parse_values("{attachment_path}")
    g, a, b = egcd(int(data["e1"]), int(data["e2"]))
    if g != 1:
        raise ValueError("Public exponents must be coprime.")

    message = (mod_pow(int(data["c1"]), a, int(data["N"])) * mod_pow(int(data["c2"]), b, int(data["N"]))) % int(data["N"])
    raw = message.to_bytes((message.bit_length() + 7) // 8, "big")
    try:
        print(raw.decode("utf-8"))
    except UnicodeDecodeError:
        print(raw.decode("latin-1"))


if __name__ == "__main__":
    main()
"""
    )


def _lcg_script(challenge: Challenge) -> str:
    attachment_path = _pick_attachment(
        challenge,
        ["attachments/stream.txt"],
        "attachments/stream.txt",
    )
    return (
        "from pathlib import Path\n\n"
        + _parse_key_value_file()
        + f"""

def main() -> None:
    data = parse_values("{attachment_path}")
    last = int(data["outputs"][-1])
    nxt = (int(data["a"]) * last + int(data["c"])) % int(data["m"])
    print("flag{{lcg_%d}}" % nxt)


if __name__ == "__main__":
    main()
"""
    )


def _crt_script(challenge: Challenge) -> str:
    attachment_path = _pick_attachment(
        challenge,
        ["attachments/congruences.txt", "attachments/output.txt", "attachments/out.txt"],
        "attachments/congruences.txt",
    )
    return (
        "import re\nfrom pathlib import Path\n\n"
        + _parse_key_value_file()
        + f"""

def egcd(a: int, b: int) -> tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x1, y1 = egcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def mod_inverse(a: int, m: int) -> int:
    g, x, _ = egcd(a, m)
    if g != 1:
        raise ValueError("Inverse does not exist.")
    return x % m


def crt(remainders: list[int], moduli: list[int]) -> int:
    total = 1
    for modulus in moduli:
        total *= modulus

    result = 0
    for remainder, modulus in zip(remainders, moduli):
        partial = total // modulus
        result += remainder * partial * mod_inverse(partial, modulus)
    return result % total


def main() -> None:
    text = Path("{attachment_path}").read_text(encoding="utf-8")
    pairs = [
        (int(a), int(b))
        for a, b in re.findall(r"x\\s*(?:=|≡)\\s*(\\d+)\\s*\\(mod\\s*(\\d+)\\)", text)
    ]
    if not pairs:
        raise ValueError("No congruences found in {attachment_path}")

    remainders = [remainder for remainder, _ in pairs]
    moduli = [modulus for _, modulus in pairs]
    value = crt(remainders, moduli)
    print("flag{{crt_%d}}" % value)


if __name__ == "__main__":
    main()
"""
    )


SUPPORTED_TEMPLATE_BUILDERS = {
    "common_modulus": _common_modulus_script,
    "low_exponent_integer_root": _integer_root_script,
    "broadcast_attack": _broadcast_attack_script,
    "lcg_state_recovery": _lcg_script,
    "crt_reconstruction": _crt_script,
}


def choose_generation_template(challenge: Challenge, templates: list[TemplateRecord]) -> str | None:
    if challenge.generator_template:
        return challenge.generator_template
    if templates:
        return templates[0].name
    return None


def generate_solver(
    challenge: Challenge,
    templates: list[TemplateRecord],
    output_root: str | Path,
) -> tuple[str | None, dict[str, str]]:
    template_name = choose_generation_template(challenge, templates)
    if template_name is None:
        return None, {"status": "no_template"}

    builder = SUPPORTED_TEMPLATE_BUILDERS.get(template_name)
    if builder is None:
        return None, {"status": "unsupported_template", "template_name": template_name}

    output_dir = Path(output_root)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{challenge.name}_{template_name}.py"
    output_path.write_text(builder(challenge), encoding="utf-8")
    return str(output_path), {"status": "generated", "template_name": template_name, "path": str(output_path)}
