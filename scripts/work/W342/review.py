"""Print every required literal reading verbatim with identifiable packet labels."""

import argparse
import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LETTER_SPACE = re.compile(r"[A-ZÅÄÖ ]+")


def verify_selection(packet_list, setting, recorded):
    remaining = list(range(len(packet_list)))
    scores = [
        sum(len(match.group()) for body in packet[setting].values() for match in LETTER_SPACE.finditer(body))
        for packet in packet_list
    ]
    for row in recorded:
        chosen = max(remaining, key=scores.__getitem__)
        remaining.remove(chosen)
        assert row == {"serial": chosen + 1, "letter_space_cells": scores[chosen]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observed", action="store_true", help="read the displayed-glyph follow-up")
    parser.add_argument("first", type=int)
    parser.add_argument("last", type=int, nargs="?")
    args = parser.parse_args()
    name = "observed.json" if args.observed else "receipt.json"
    receipt = json.loads((ROOT / "results/work/W342" / name).read_bytes())
    encoded = (ROOT / receipt["output"]["path"]).read_bytes()
    assert hashlib.sha256(encoded).hexdigest() == receipt["output"]["sha256"]
    outputs = json.loads(encoded)
    last = args.last if args.last is not None else args.first
    if not 1 <= args.first <= last <= len(receipt["menu"]):
        parser.error(f"Expected one-based indices in the {len(receipt['menu'])}-setting menu")
    for index in range(args.first - 1, last):
        heading = receipt["menu"][index]
        print(f"\nSETTING {index + 1} {heading}")
        packets = [("EYE", outputs["eyes"][index])]
        for arm, selections in receipt["null_reading_selection"].items():
            verify_selection(outputs[arm], index, selections[index])
            for entry in selections[index]:
                serial = entry["serial"]
                packets.append((f"{arm.upper()} {serial}", outputs[arm][serial - 1][index]))
        for label, packet in packets:
            print(label)
            for short, plain in zip(SHORT_NAMES, packet.values()):
                assert len(plain.splitlines()) == 1
                print(f"{short} |{plain}|")


if __name__ == "__main__":
    main()
