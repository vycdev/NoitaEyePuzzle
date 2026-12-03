"""Replay W045 certificates from physical rows, independently of the CSV screen."""

import itertools
import json
import re
from collections import Counter

from scripts import corpus


def replay(result):
    passages = result["passages"]
    quotes = result["quotes"]
    raw_messages = corpus.load()
    panels = {side[0] for passage in passages.values() for side in passage}
    raw_trigrams = {
        panel: corpus.triangles(raw_messages[panel]["rows"]) for panel in panels
    }

    expected_cells = set(itertools.product(passages, quotes))
    actual_cells = Counter((cell["passage"], cell["quote"]) for cell in result["cells"])
    if actual_cells != dict.fromkeys(expected_cells, 1):
        raise ValueError("Missing or repeated cell")

    replayed = []
    for cell in result["cells"]:
        quote = quotes[cell["quote"]]
        source = re.sub(r"[^A-ZÅÄÖ]", "", quote["literal"])
        double = re.search(r"(.)\1", source)
        start = double.end() if double else len(source)
        ends = passages[cell["passage"]]
        if any(len(source) > stop - begin for _, begin, stop in ends):
            expected = "quote_does_not_fit"
        elif not double:
            expected = "no_double"
        elif len(source) - start < 5:
            expected = "short_suffix"
        else:
            expected = None
        if expected is not None:
            if cell["status"] != expected:
                raise ValueError(f"Ineligible cell differs: {cell}")
            continue

        # Body index 0 is raw trigram 1. Reconstruct from the eye rows.
        pair = [
            raw_trigrams[panel][begin + start + 1:begin + len(source) + 1]
            for panel, begin, _ in ends
        ]
        left, right = pair
        if len(left) != len(source) - start or len(right) != len(left):
            raise ValueError(f"Truncated physical suffix: {cell}")
        if [item["value"] for item in left] != cell["left_suffix"]:
            raise ValueError(f"Left suffix differs: {cell}")
        if [item["value"] for item in right] != cell["right_suffix"]:
            raise ValueError(f"Right suffix differs: {cell}")
        conflicts = [(a, b) for a, b in zip(left, right) if a["digits"] != b["digits"]]
        first = None
        if conflicts:
            a, b = conflicts[0]
            offset = a["index"] - ends[0][1] - 1
            first = {
                "quote_offset": offset,
                "source_letter": source[offset],
                "left_body_index": a["index"] - 1,
                "right_body_index": b["index"] - 1,
                "left_value": int("".join(map(str, a["digits"])), 5),
                "right_value": int("".join(map(str, b["digits"])), 5),
            }
        expected = "contradiction" if conflicts else "survivor"
        if cell["status"] != expected or cell["mismatch_count"] != len(conflicts):
            raise ValueError(f"Replay status or mismatch count differs: {cell}")
        if cell["first_contradiction"] != first:
            raise ValueError(f"First contradiction differs: {cell}")
        replayed.append({
            "passage": cell["passage"],
            "quote": cell["quote"],
            "compared": len(left),
            "mismatch_count": len(conflicts),
            "first_contradiction": first,
            "first_pair_raw_indices": [a["index"], b["index"]] if conflicts else None,
            "first_pair_base5": [a["digits"], b["digits"]] if conflicts else None,
        })

    return {
        "menu_cells": len(actual_cells),
        "eligible_cells": len(replayed),
        "replayed_pairs": sum(item["compared"] for item in replayed),
        "cells": replayed,
    }


def main():
    receipt = corpus.ROOT / "results/work/W045/SCREEN.json"
    result = json.loads(receipt.read_text(encoding="utf-8"))
    print(json.dumps(replay(result), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
