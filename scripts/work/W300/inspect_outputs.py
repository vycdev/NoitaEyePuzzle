"""Print complete Eye and selected null bodies for literal inspection."""

import argparse
import json

from trial import GENERATED, PANELS, RESULTS


def show(stem, first, last, arm):
    receipt = json.loads((RESULTS / f"{stem}.json").read_text(encoding="utf-8"))
    columns = json.loads((GENERATED / f"{stem}_outputs.json").read_text(encoding="utf-8"))
    for number, (label, texts) in enumerate(columns.items(), 1):
        if not first <= number <= last:
            continue
        cell = next(cell for cell in receipt["menu"] if cell["cell"] == label)
        if arm == "block_order":
            cell = cell["block_order"]
            nulls = texts["block_order"]
            print(f"\n{number}. {label} BLOCK-ORDER NULL")
        else:
            nulls = texts["nulls"]
            print(f"\n{number}. {label} EYES")
            for panel, body in zip(PANELS, texts["eye"]):
                print(panel, body)
        draw = cell["null_packet"]
        body_draw, body_name = cell["null_body"]
        print(f"NULL PACKET {draw}")
        for panel, body in zip(PANELS, nulls[draw - 1]):
            print(panel, body)
        if body_draw != draw:
            print(f"NULL RUN {body_draw}", body_name, nulls[body_draw - 1][PANELS.index(body_name)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stem")
    parser.add_argument("first", type=int)
    parser.add_argument("last", type=int)
    parser.add_argument("--arm", choices=("prefix24", "block_order"), default="prefix24")
    args = parser.parse_args()
    show(args.stem, args.first, args.last, args.arm)
