import ast
from pathlib import Path


def main() -> None:
    values = {}
    for line in Path("attachments/stream.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        raw = value.strip()
        if raw.startswith("["):
            values[key.strip()] = ast.literal_eval(raw)
        else:
            values[key.strip()] = int(raw)

    last = values["outputs"][-1]
    nxt = (values["a"] * last + values["c"]) % values["m"]
    print(f"flag{{lcg_{nxt}}}")


if __name__ == "__main__":
    main()
