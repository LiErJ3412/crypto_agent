from pathlib import Path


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
    values = {}
    for line in Path("attachments/output.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        values[key.strip()] = int(value.strip())

    g, a, b = egcd(values["e1"], values["e2"])
    if g != 1:
        raise ValueError("Public exponents must be coprime.")

    m = (mod_pow(values["c1"], a, values["N"]) * mod_pow(values["c2"], b, values["N"])) % values["N"]
    data = m.to_bytes((m.bit_length() + 7) // 8, "big")
    print(data.decode("utf-8"))


if __name__ == "__main__":
    main()
