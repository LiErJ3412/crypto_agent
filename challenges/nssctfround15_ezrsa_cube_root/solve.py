from pathlib import Path


def integer_cuberoot(value: int) -> int:
    low, high = 0, 1
    while high ** 3 <= value:
        high <<= 1
    while low < high:
        mid = (low + high + 1) // 2
        cube = mid ** 3
        if cube <= value:
            low = mid
        else:
            high = mid - 1
    return low


def main() -> None:
    values = {}
    for line in Path("attachments/out.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        values[key.strip()] = int(value.strip())

    message = integer_cuberoot(values["c"])
    raw = message.to_bytes((message.bit_length() + 7) // 8, "big")
    print(raw.decode("utf-8"))


if __name__ == "__main__":
    main()
