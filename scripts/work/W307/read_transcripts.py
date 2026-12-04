"""Display every complete Eye body and selected control body for chosen settings."""

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stem", choices=("trial", "ciphertext", "row_order", "source_pairs"))
    parser.add_argument("first", type=int, help="first one-based setting")
    parser.add_argument("last", type=int, help="last one-based setting, inclusive")
    args = parser.parse_args()
    path = ROOT / "generated/work_W307/scratch" / f"{args.stem}_outputs.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    assert 1 <= args.first <= args.last <= len(rows)
    for i, row in enumerate(rows[args.first - 1:args.last], args.first):
        selected = row["read_null_id"]
        eyes, null = row["eyes"], row["nulls"][selected - 1]
        print(f"\n{i:02d} {row['setting']}")
        for label, packet in (("Eye", eyes), (f"Null {selected:02d}", null)):
            for name, result in packet.items():
                displays = (("row-local", result["row_local"]), ("canonical", result["canonical"])) \
                    if args.stem == "row_order" else (("literal", result),)
                for display, line in displays:
                    print(f"{label} {name} {display} [{len(line):3d}] |{line}|")


if __name__ == "__main__":
    main()
