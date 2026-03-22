from pathlib import Path


def main() -> None:
    values = {}
    for line in Path("attachments/instance.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        values[key.strip()] = int(value.strip())

    p = values["hint"] ^ (values["e"] + 10086)
    q = values["n"] // p
    phi = (p - 1) * (q - 1)
    d = pow(values["e"], -1, phi)
    message = pow(values["c"], d, values["n"])
    raw = message.to_bytes((message.bit_length() + 7) // 8, "big")
    print(raw.decode("utf-8"))


if __name__ == "__main__":
    main()
