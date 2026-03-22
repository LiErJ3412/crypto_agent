from __future__ import annotations

from pathlib import Path

from crypto_agent.models import Challenge, TemplateRecord


def _common_modulus_script() -> str:
    return """from pathlib import Path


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
    data = {}
    for line in Path("attachments/output.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        data[key.strip()] = int(value.strip())

    g, a, b = egcd(data["e1"], data["e2"])
    if g != 1:
        raise ValueError("Public exponents must be coprime.")

    message = (mod_pow(data["c1"], a, data["N"]) * mod_pow(data["c2"], b, data["N"])) % data["N"]
    raw = message.to_bytes((message.bit_length() + 7) // 8, "big")
    print(raw.decode("utf-8"))


if __name__ == "__main__":
    main()
"""


def _lcg_script() -> str:
    return """import ast
from pathlib import Path


def main() -> None:
    data = {}
    for line in Path("attachments/stream.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        raw = value.strip()
        if raw.startswith("["):
            data[key.strip()] = ast.literal_eval(raw)
        else:
            data[key.strip()] = int(raw)

    nxt = (data["a"] * data["outputs"][-1] + data["c"]) % data["m"]
    print(f"flag{{lcg_{nxt}}}")


if __name__ == "__main__":
    main()
"""


def _crt_script() -> str:
    return """import re
from pathlib import Path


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
    text = Path("attachments/congruences.txt").read_text(encoding="utf-8")
    pairs = [(int(a), int(b)) for a, b in re.findall(r"x\\s*[≡=]\\s*(\\d+)\\s*\\(mod\\s*(\\d+)\\)", text)]
    if not pairs:
        raise ValueError("No congruences found in attachments/congruences.txt")

    remainders = [remainder for remainder, _ in pairs]
    moduli = [modulus for _, modulus in pairs]
    value = crt(remainders, moduli)
    print(f"flag{{crt_{value}}}")


if __name__ == "__main__":
    main()
"""


SUPPORTED_TEMPLATE_BUILDERS = {
    "common_modulus": _common_modulus_script,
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
    output_path.write_text(builder(), encoding="utf-8")
    return str(output_path), {"status": "generated", "template_name": template_name, "path": str(output_path)}
