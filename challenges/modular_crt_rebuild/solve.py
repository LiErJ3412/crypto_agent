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
    total_modulus = 1
    for modulus in moduli:
        total_modulus *= modulus

    result = 0
    for remainder, modulus in zip(remainders, moduli):
        partial = total_modulus // modulus
        result += remainder * partial * mod_inverse(partial, modulus)
    return result % total_modulus


def main() -> None:
    value = crt([42, 88, 94], [101, 103, 107])
    print(f"flag{{crt_{value}}}")


if __name__ == "__main__":
    main()
