from pathlib import Path


BLOCK_SIZE = 4


def pad(length: int) -> bytes:
    out = b"\x80"
    while (length + len(out) + 4) % BLOCK_SIZE != 0:
        out += b"\x00"
    out += length.to_bytes(4, "big")
    return out


def compress(state: int, block: bytes, constant: int) -> int:
    value = int.from_bytes(block, "big")
    state = ((state ^ value) + constant) & 0xFFFFFFFF
    return ((state << 5) | (state >> 27)) & 0xFFFFFFFF


def continue_hash(state: int, total_length_before_append: int, suffix: bytes, constant: int) -> int:
    data = suffix + pad(total_length_before_append + len(suffix))
    current = state
    for index in range(0, len(data), BLOCK_SIZE):
        current = compress(current, data[index:index + BLOCK_SIZE], constant)
    return current


def main() -> None:
    values = {}
    for line in Path("attachments/hash_case.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()

    secret_length = int(values["secret_length"])
    constant = int(values["constant"], 16)
    observed = int(values["observed_digest"], 16)
    message = values["message"].encode("utf-8")
    suffix = values["append"].encode("utf-8")

    original_padding = pad(secret_length + len(message))
    forged = continue_hash(
        observed,
        secret_length + len(message) + len(original_padding),
        suffix,
        constant,
    )
    print(f"flag{{toylen_{forged:08x}}}")


if __name__ == "__main__":
    main()
