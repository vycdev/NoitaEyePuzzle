"""Replay the frozen W362 indicator rule and its same-row-pair null."""

import csv
import hashlib
import io
import json
import random
import sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles

OUT = ROOT / "results/work/W362/extraction.json"
JSON_INPUT = "data/derived/messages.json"
CSV_INPUT = "data/derived/trigrams.csv"
SIDES = ("east", "west")
DRAWS = 999
SEED = 362


def saved_point(glyph):
    return [glyph["row"], glyph["x2"], glyph["orientation"]]


def down_tips(message, lookup_shift=0):
    columns = defaultdict(list)
    points = {}
    for glyph in message["glyphs"]:
        points[glyph["row"], glyph["col"]] = glyph
        columns[glyph["x2"]].append(glyph)

    candidates = []
    for trigram in message["trigrams"]:
        if trigram["type"] != "up":
            continue
        left, right, tip = (points[tuple(coord)] for coord in trigram["coordinates"])
        top = left["row"]
        assert right["row"] == top and tip["row"] == top + 1
        assert left["x2"] + 1 == tip["x2"] == right["x2"] - 1
        fourth = max(
            (point for point in columns[tip["x2"] + lookup_shift] if point["row"] < top),
            key=lambda point: point["row"],
            default=None,
        )
        candidates.append({
            "index": trigram["index"],
            "pair": trigram["row_pair"],
            "value": trigram["value"],
            "triangle": [saved_point(glyph) for glyph in (left, right, tip)],
            "fourth": saved_point(fourth) if fourth is not None else None,
        })
    return sorted(candidates, key=lambda anchor: (anchor["pair"], anchor["triangle"][2][1]))


def selected_anchors(candidates, marker):
    return [
        anchor for anchor in candidates
        if anchor["index"] > 0 and anchor["fourth"] is not None and anchor["value"] == marker
    ]


def string_of(anchors):
    return "".join(str(anchor["fourth"][2]) for anchor in anchors)


def plant():
    rows = [list(map(int, row)) for row in ("231000", "100420", "230230", "100100")]
    glyphs = [
        dict(row=r, col=c, x2=2 * c + r % 2, orientation=digit)
        for r, line in enumerate(rows) for c, digit in enumerate(line)
    ]
    message = {"trigrams": triangles(rows), "glyphs": glyphs}
    marker = message["trigrams"][0]["value"]
    assert marker == 66
    candidates = down_tips(message)
    assert candidates[0]["index"] == 0 and candidates[0]["fourth"] is None
    selected = selected_anchors(candidates, marker)
    assert [anchor["index"] for anchor in selected] == [4, 6]
    assert [anchor["fourth"] for anchor in selected] == [[1, 1, 1], [1, 7, 4]]
    shifted = selected_anchors(down_tips(message, lookup_shift=2), marker)
    assert [anchor["fourth"] for anchor in shifted] == [[1, 3, 0], [1, 9, 2]]
    assert string_of(selected) == "14" and string_of(shifted) == "02"
    return {"selected": selected, "shifted": shifted, "output": "14", "shifted_output": "02"}


def inspect_panel(message, canonical_csv):
    trigrams = message["trigrams"]
    assert trigrams == triangles(message["rows"])
    assert [row["value"] for row in trigrams] == message["values"]
    assert len(trigrams) == len(canonical_csv)
    for trigram, row in zip(trigrams, canonical_csv):
        assert row["index"] == str(trigram["index"])
        assert row["row_pair"] == str(trigram["row_pair"])
        assert row["type"] == trigram["type"]
        assert row["digits_base5"] == "".join(map(str, trigram["digits"]))
        assert row["value"] == str(trigram["value"])
    marker = int(canonical_csv[0]["value"])
    candidates = down_tips(message)
    selected = selected_anchors(candidates, marker)
    later_matches = [row for row in trigrams[1:] if row["value"] == marker]
    output = string_of(selected)
    return {
        "marker": marker,
        "later_match_indices": [row["index"] for row in later_matches],
        "down_tips": candidates,
        "selected": [anchor["index"] for anchor in selected],
        "output": output,
        "pairs": comb(len(output), 2),
        "collisions": collisions(output),
    }


def collisions(digits):
    return sum(comb(n, 2) for n in Counter(digits).values())


def strata(panel):
    selected = set(panel["selected"])
    pool = defaultdict(list)
    count = Counter()
    for anchor in panel["down_tips"]:
        if anchor["index"] > 0 and anchor["fourth"] is not None:
            pair = anchor["pair"]
            pool[pair].append(anchor["fourth"][2])
            count[pair] += anchor["index"] in selected
    return [(pool[pair], count[pair]) for pair in sorted(pool) if count[pair]]


def column_display(panels, side):
    strings = [panels[name]["output"] for name in NAMES if name.startswith(side)]
    width = max(map(len, strings))
    return ["".join(row[column] if column < len(row) else "." for row in strings)
            for column in range(width)]


def screen(panels):
    pools = {name: strata(panel) for name, panel in panels.items()}
    generator = random.Random(SEED)
    draws = []
    for _ in range(DRAWS):
        totals = dict.fromkeys(SIDES, 0)
        for name in NAMES:
            observed = [digit for pool, count in pools[name]
                        for digit in generator.sample(pool, count)]
            totals["east" if name.startswith("east") else "west"] += collisions(observed)
        draws.append(totals)

    side_summary = {}
    for side in SIDES:
        group = [panel for name, panel in panels.items() if name.startswith(side)]
        observed = sum(panel["collisions"] for panel in group)
        hist = Counter(draw[side] for draw in draws)
        upper = 1 + sum(n for score, n in hist.items() if score >= observed)
        support = sum(len(panel["selected"]) >= 2 for panel in group)
        side_summary[side] = {
            "observed": observed,
            "pair_ceiling": sum(panel["pairs"] for panel in group),
            "panels_with_two": support,
            "histogram": dict(sorted(hist.items())),
            "inclusive_tail_numerator": upper,
            "adjusted_tail_numerator": min(DRAWS + 1, len(SIDES) * upper),
            "tail_denominator": DRAWS + 1,
        }
    return {
        "menu_size": len(SIDES),
        "seed": SEED,
        "draw_count": DRAWS,
        "draws": draws,
        "sides": side_summary,
        "bilateral_pass": all(row["panels_with_two"] >= 2
                              and row["adjusted_tail_numerator"] <= 50
                              for row in side_summary.values()),
    }


def main():
    planted = plant()
    inputs = {path: (ROOT / path).read_bytes() for path in (JSON_INPUT, CSV_INPUT)}
    messages = json.loads(inputs[JSON_INPUT])["messages"]
    by_panel = defaultdict(list)
    for entry in csv.DictReader(io.StringIO(inputs[CSV_INPUT].decode("utf-8"))):
        by_panel[entry["message"]].append(entry)
    assert set(messages) == set(by_panel) == set(NAMES)
    panels = {name: inspect_panel(messages[name], by_panel[name]) for name in NAMES}
    test = screen(panels)
    result = {
        "inputs_sha256": {path: hashlib.sha256(data).hexdigest() for path, data in inputs.items()},
        "plant": planted,
        "order": NAMES,
        "panels": panels,
        "display_columns": {side: column_display(panels, side) for side in SIDES},
        "test": test,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({side: test["sides"][side] for side in SIDES}, indent=2))
    print("Panel strings:", {name: panel["output"] for name, panel in panels.items()})


if __name__ == "__main__":
    main()
