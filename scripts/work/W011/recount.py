"""Recount W011's two trigram supports from CSV and saved physical geometry."""

import csv
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))
from corpus import NAMES, triangles


SHAPES = ("down-tip", "up-tip")
REPO_TYPE = {"down-tip": "up", "up-tip": "down"}
CANONICAL = {"down-tip": (0, 2, 1), "up-tip": (2, 0, 1)}
EGG = {"down-tip": (1, 2, 0), "up-tip": (1, 0, 2)}
MASTER_SWAPS = {"down-tip": (0, 1, 4, 3, 2), "up-tip": (0, 3, 2, 1, 4)}
COMMON_RELABEL = (0, 2, 3, 4, 1)
REPRESENTATIONS = ("literal", "canonical", "master")


def reorder(items, order):
    return tuple(items[index] for index in order)


def base5(digits):
    a, b, c = digits
    return 25 * a + 5 * b + c


def canonical_to_master(digits, shape):
    return reorder(MASTER_SWAPS[shape], digits[::-1])


def geometry_triples(glyphs, rows):
    """Use horizontal adjacency and the tip row, independent of stored types."""
    assert len(rows) % 2 == 0
    expected = {(r, c): value for r, row in enumerate(rows) for c, value in enumerate(row)}
    assert len(glyphs) == len(expected)
    assert {(g["row"], g["col"]): g["orientation"] for g in glyphs} == expected
    strips = [[] for _ in range(len(rows) // 2)]
    for glyph in glyphs:
        assert glyph["x2"] == 2 * glyph["col"] + glyph["row"] % 2
        assert glyph["orientation"] in range(5)
        strips[glyph["row"] // 2].append(glyph)

    for pair, strip in enumerate(strips):
        strip.sort(key=lambda glyph: glyph["x2"])
        assert [glyph["x2"] for glyph in strip] == list(range(len(strip)))
        assert len(strip) % 3 == 0
        for start in range(0, len(strip), 3):
            left, tip, right = triple = strip[start:start + 3]
            assert left["row"] == right["row"] and abs(tip["row"] - left["row"]) == 1
            shape = "down-tip" if tip["row"] > left["row"] else "up-tip"
            yield pair, shape, triple


def readings(triple, shape):
    literal = tuple(glyph["orientation"] for glyph in triple)
    canonical = reorder(literal, CANONICAL[shape])
    assert reorder(literal, EGG[shape])[::-1] == canonical
    master = reorder(reorder(MASTER_SWAPS[shape], literal), EGG[shape])
    assert master == canonical_to_master(canonical, shape)
    return literal, canonical, master


def check_plant():
    rows = [[4, 2, 1], [0, 3, 2]]
    glyphs = [dict(row=r, col=c, x2=2 * c + r % 2, orientation=value)
              for r, row in enumerate(rows) for c, value in enumerate(row)]
    observed = [(pair, shape, tuple(map(base5, readings(triple, shape))))
                for pair, shape, triple in geometry_triples(glyphs, rows)]
    assert observed == [(0, "down-tip", (102, 110, 22)), (0, "up-tip", (82, 66, 82))]


def support_summary(buckets):
    down, up = (set(buckets[shape]) for shape in SHAPES)
    union = down | up
    return {"down_tip_types": len(down), "up_tip_types": len(up),
            "union": len(union), "intersection": len(down & up),
            "down_tip_only": len(down - up), "up_tip_only": len(up - down),
            "union_min": min(map(base5, union)), "union_max": max(map(base5, union)),
            "missing_values": sorted(set(range(125)) - {base5(digits) for digits in union})}


def check_relabel(normal, relabelled):
    for shape in SHAPES:
        transported = {reorder(COMMON_RELABEL, digits): count
                       for digits, count in normal[shape].items()}
        assert relabelled[shape] == transported
    down, up = (set(normal[shape]) for shape in SHAPES)
    relabelled_down, relabelled_up = (set(relabelled[shape]) for shape in SHAPES)
    assert relabelled_down | relabelled_up == {reorder(COMMON_RELABEL, d) for d in down | up}
    assert relabelled_down & relabelled_up == {reorder(COMMON_RELABEL, d) for d in down & up}


def write_counts(path, counts):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["value", "base5"]
                        + [f"{name}_{shape}" for name in REPRESENTATIONS for shape in SHAPES]
                        + [f"canonical_to_master_{shape}" for shape in SHAPES])
        for value in range(125):
            digits = value // 25, value // 5 % 5, value % 5
            writer.writerow([value, "".join(map(str, digits))]
                            + [counts[name][shape][digits] for name in REPRESENTATIONS for shape in SHAPES]
                            + [base5(canonical_to_master(digits, shape)) for shape in SHAPES])


def main(output):
    check_plant()
    json_path = "data/derived/messages.json"
    csv_path = "data/derived/trigrams.csv"
    json_bytes = (ROOT / json_path).read_bytes()
    csv_bytes = (ROOT / csv_path).read_bytes()
    payload = json.loads(json_bytes)
    assert payload["orientation_labels"] == ["center", "up", "right", "down", "left"]
    messages = payload["messages"]
    assert set(messages) == set(NAMES)
    csv_rows = list(csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))))

    counts = {name: {shape: Counter() for shape in SHAPES} for name in REPRESENTATIONS}
    relabelled = {name: {shape: Counter() for shape in SHAPES} for name in REPRESENTATIONS}
    geometry_rows = []
    per_message = {}
    glyph_count = 0

    for name in NAMES:
        message = messages[name]
        assert triangles(message["rows"]) == message["trigrams"], name
        observed_trigrams = []
        local = {shape: Counter() for shape in SHAPES}
        glyph_count += len(message["glyphs"])
        for index, (pair, shape, triple) in enumerate(geometry_triples(message["glyphs"], message["rows"])):
            variants = readings(triple, shape)
            canonical = variants[1]
            coordinates = [[g["row"], g["col"]] for g in reorder(triple, CANONICAL[shape])]
            observed_trigrams.append(dict(index=index, row_pair=pair, type=REPO_TYPE[shape],
                                          coordinates=coordinates, digits=list(canonical), value=base5(canonical)))
            geometry_rows.append(dict(message=name, index=str(index), row_pair=str(pair), type=REPO_TYPE[shape],
                                      digits_base5="".join(map(str, canonical)), value=str(base5(canonical))))
            for label, digits in zip(REPRESENTATIONS, variants):
                counts[label][shape][digits] += 1
                relabelled[label][shape][reorder(COMMON_RELABEL, digits)] += 1
            local[shape][variants[0]] += 1

        assert observed_trigrams == message["trigrams"], name
        assert [item["value"] for item in observed_trigrams] == message["values"], name
        per_message[name] = {shape: {"occurrences": sum(local[shape].values()), "types": len(local[shape])}
                             for shape in SHAPES}

    assert len(geometry_rows) == 1036 and glyph_count == 3 * len(geometry_rows)
    assert geometry_rows == csv_rows
    for name in REPRESENTATIONS:
        check_relabel(counts[name], relabelled[name])

    report = {
        "inputs_sha256": {json_path: hashlib.sha256(json_bytes).hexdigest(),
                          csv_path: hashlib.sha256(csv_bytes).hexdigest()},
        "glyphs_replayed": glyph_count,
        "trigrams_replayed": len(geometry_rows),
        "orientation_occurrences": {shape: sum(counts["literal"][shape].values()) for shape in SHAPES},
        "message_order": NAMES,
        "per_message": per_message,
        "supports": {name: support_summary(counts[name]) for name in REPRESENTATIONS},
        "common_relabel": {"permutation": COMMON_RELABEL, "exact_transport": True,
                           "supports": {name: support_summary(relabelled[name]) for name in REPRESENTATIONS}},
        "controls": {"planted_strip": "passed", "egg_reversal": len(geometry_rows),
                     "matches_saved_json_and_csv": len(geometry_rows)},
    }
    output.mkdir(parents=True, exist_ok=True)
    write_counts(output / "type_counts.csv", counts)
    (output / "recount.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"occurrences": report["orientation_occurrences"], "supports": report["supports"]}))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run without Python optimization to keep all audit checks")
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "results/work/W011")
