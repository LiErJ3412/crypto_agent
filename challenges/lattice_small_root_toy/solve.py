from pathlib import Path


def main() -> None:
    values = {}
    for line in Path("attachments/params.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        values[key.strip()] = int(value.strip())

    for candidate in range(values["bound"]):
        if (candidate * candidate + values["a"] * candidate + values["c"]) % values["N"] == 0:
            print(f"flag{{small_root_{candidate}}}")
            return

    raise ValueError("No bounded root found.")


if __name__ == "__main__":
    main()
