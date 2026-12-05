"""Audit the locally quoted F2248-3/14 values against the derived carriers."""

import csv
import hashlib
import json
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, triangles


NOTE = ROOT / "notes/gather/GATHER_2248.md"
MESSAGES = ROOT / "data/derived/messages.json"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
OUTPUT = ROOT / "results/work/W406/audit.json"
EAST = tuple(name for name in NAMES if name.startswith("east"))
SCOPES = ("raw", "frame", "body")
LABELS = ["center", "up", "right", "down", "left"]
VISUAL_QUOTE = (
    b'Rb%P^-k=8]Jfb^@.q(/n"=-Q!prH_q53 HSa:.5fOLPJ3P-O3Qh?%8#K[cAQI'
    b':>%94g+jX$j3g$SIKphV_oq/0L?>,AY<-`KP'
)
REPORTED = [451, 413, 384, 281, 232]
REPORTED_SIZES = [297, 354, 411, 357, 342]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_quote():
    lines = NOTE.read_bytes().splitlines()
    quote_line, = (line for line in lines if line.startswith(b"| F2248-3 |"))
    quote = quote_line.split(b'prints one message\'s decode as "', 1)[1]
    quote = quote.split(b'" and calls it ', 1)[0]
    assert quote == VISUAL_QUOTE and quote.isascii()
    census_line, = (line for line in lines if line.startswith(b"| F2248-14 |"))
    census_line = census_line.decode("utf-8")
    reported = re.search(
        r"눈 1,761개 \(가운데 (\d+), 위 (\d+), 오른쪽 (\d+), 아래 (\d+), 왼쪽 (\d+)\)",
        census_line,
    )
    assert list(map(int, reported.groups())) == REPORTED
    panel_sizes = re.search(
        r"counts are (\d+), (\d+), (\d+), (\d+), (\d+) and they sum", census_line
    )
    assert list(map(int, panel_sizes.groups())) == REPORTED_SIZES
    return quote


def scopes(all_pupils, frame_pupils):
    raw = Counter(all_pupils)
    frame = Counter(frame_pupils)
    assert sum(frame.values()) == 3 and all(frame[d] <= raw[d] for d in range(5))
    return {
        scope: [counts[d] for d in range(5)]
        for scope, counts in (("raw", raw), ("frame", frame), ("body", raw - frame))
    }


def physical_counts(rows, physical_triangles, glyphs=None):
    if glyphs is None:
        pupils = {(r, c): value for r, row in enumerate(rows) for c, value in enumerate(row)}
    else:
        pupils = {(g["row"], g["col"]): g["orientation"] for g in glyphs}
        assert len(pupils) == len(glyphs)
        assert all(g["x2"] == 2 * g["col"] + g["row"] % 2 for g in glyphs)
        assert pupils == {
            (r, c): value for r, row in enumerate(rows) for c, value in enumerate(row)
        }
    frame = [pupils[tuple(coord)] for coord in physical_triangles[0]["coordinates"]]
    return scopes(pupils.values(), frame)


def inverse5(value):
    first, rest = divmod(value, 25)
    second, third = divmod(rest, 5)
    return first, second, third


def collect():
    payload = json.loads(MESSAGES.read_bytes())
    assert payload["orientation_labels"] == LABELS
    assert tuple(payload["messages"]) == tuple(NAMES)
    csv_rows = {name: [] for name in NAMES}
    with TRIGRAMS.open(encoding="ascii", newline="") as stream:
        for record in csv.DictReader(stream):
            records = csv_rows[record["message"]]
            assert int(record["index"]) == len(records)
            records.append(record)

    panels = {}
    for engine_id, name in enumerate(NAMES):
        stored = payload["messages"][name]
        rows = stored["rows"]
        physical_triangles = triangles(rows)
        values = [t["value"] for t in physical_triangles]
        assert stored["engine_id"] == engine_id and stored["values"] == values
        assert physical_triangles == stored["trigrams"]
        assert values[1] == 66
        assert len(csv_rows[name]) == len(values)
        decoded = []
        for record, physical in zip(csv_rows[name], physical_triangles):
            assert int(record["value"]) == physical["value"]
            assert int(record["row_pair"]) == physical["row_pair"]
            assert record["type"] == physical["type"]
            digits = inverse5(int(record["value"]))
            assert digits == tuple(physical["digits"])
            assert record["digits_base5"] == "".join(map(str, digits))
            decoded.append(digits)
        json_counts = physical_counts(rows, physical_triangles, stored["glyphs"])
        csv_counts = scopes((d for digits in decoded for d in digits), decoded[0])
        assert json_counts == csv_counts
        panels[name] = {"rows": rows, "values": values, "json": json_counts, "csv": csv_counts}
    return panels


def carrier_menu(values, offset=32):
    carriers = {}
    for name in NAMES:
        raw = bytes(value + offset for value in values[name])
        carriers[f"{name}/raw"] = raw
        carriers[f"{name}/body"] = raw[1:]
    return carriers


def east_totals(vectors):
    return {
        scope: [sum(vectors[name][scope][d] for name in EAST) for d in range(5)]
        for scope in SCOPES
    }


def differences(quote, carrier):
    mismatch = next((i for i, (q, c) in enumerate(zip(quote, carrier)) if q != c), None)
    if mismatch is None and len(quote) != len(carrier):
        mismatch = min(len(quote), len(carrier))
    first = None
    if mismatch is not None:
        first = {
            "offset": mismatch,
            "quote": chr(quote[mismatch]) if mismatch < len(quote) else None,
            "carrier": chr(carrier[mismatch]) if mismatch < len(carrier) else None,
        }

    size = 0
    starts = []
    previous = [0] * (len(carrier) + 1)
    for q_end, byte in enumerate(quote, 1):
        current = [0] * (len(carrier) + 1)
        for c_end, other in enumerate(carrier, 1):
            if byte == other:
                length = previous[c_end - 1] + 1
                current[c_end] = length
                if length > size:
                    size, starts = length, []
                if length == size:
                    starts.append([q_end - length, c_end - length])
        previous = current

    deletions = []
    if abs(len(quote) - len(carrier)) == 1:
        longer, shorter = (quote, carrier) if len(quote) > len(carrier) else (carrier, quote)
        side = "quote" if len(quote) > len(carrier) else "carrier"
        deletions = [
            {"side": side, "offset": i, "byte": chr(byte)}
            for i, byte in enumerate(longer)
            if longer[:i] + longer[i + 1:] == shorter
        ]
    return {
        "length": len(carrier),
        "first_left_aligned_discrepancy": first,
        "longest_exact_span": {"length": size, "starts_quote_carrier": sorted(starts)},
        "exact_single_deletion_witnesses": deletions,
    }


def controls(panels, quote, canonical, base_vectors):
    base_totals = east_totals(base_vectors)
    base_values = {name: panel["values"] for name, panel in panels.items()}

    def evaluate(values, vectors, offset=32):
        menu = carrier_menu(values, offset)
        totals = east_totals(vectors)
        per_panel = {
            scope: [name for name in EAST if vectors[name][scope] != base_vectors[name][scope]]
            for scope in SCOPES
        }
        return {
            "changed_carriers": [key for key, carrier in menu.items() if carrier != canonical[key]],
            "quote_exact_matches": [key for key, carrier in menu.items() if carrier == quote],
            "carrier_sha256": {key: digest(carrier) for key, carrier in menu.items()},
            "east_totals": totals,
            "east_scope_changed": {scope: totals[scope] != base_totals[scope] for scope in SCOPES},
            "east_panels_changed": per_panel,
            "reported_raw_vector_agrees": totals["raw"] == REPORTED,
        }

    def mutate_rows(overrides):
        values, vectors = base_values.copy(), base_vectors.copy()
        try:
            for name, rows in overrides.items():
                physical = triangles(rows)
                values[name] = [t["value"] for t in physical]
                vectors[name] = physical_counts(rows, physical)
        except ValueError as error:
            return {"geometry_rejection": str(error)}
        return evaluate(values, vectors)

    results = {"offset_31": evaluate(base_values, base_vectors, offset=31)}
    frame_rows = [row.copy() for row in panels["east1"]["rows"]]
    frame_rows[0][0] = (frame_rows[0][0] + 1) % 5
    results["east1_frame_pupil"] = mutate_rows({"east1": frame_rows})
    swapped_rows = panels["east1"]["rows"].copy()
    swapped_rows[2], swapped_rows[3] = swapped_rows[3], swapped_rows[2]
    results["east1_rows_3_4"] = mutate_rows({"east1": swapped_rows})
    for first, second in combinations(range(5), 2):
        permutation = list(range(5))
        permutation[first], permutation[second] = permutation[second], permutation[first]
        overrides = {
            name: [[permutation[d] for d in row] for row in panel["rows"]]
            for name, panel in panels.items()
        }
        results[f"directions_{first}_{second}"] = mutate_rows(overrides)
    return results


def main():
    started = perf_counter()
    quote = read_quote()
    panels = collect()
    canonical = carrier_menu({name: panel["values"] for name, panel in panels.items()})
    exact = [key for key, carrier in canonical.items() if carrier == quote]
    vectors = {name: panel["json"] for name, panel in panels.items()}
    sizes = [sum(vectors[name]["raw"]) for name in EAST]
    totals = east_totals(vectors)
    census_agrees = totals["raw"] == REPORTED and sizes == REPORTED_SIZES
    result = {
        "input_sha256": {path.name: digest(path.read_bytes()) for path in (MESSAGES, TRIGRAMS)},
        "quote": {"ascii": quote.decode("ascii"), "hex": quote.hex(), "bytes": len(quote),
                  "sha256": digest(quote)},
        "canonical": {"settings": len(canonical), "exact_matches": exact,
                      "carrier_sha256": {key: digest(carrier) for key, carrier in canonical.items()},
                      "diagnostics": {k: differences(quote, c) for k, c in canonical.items()}},
        "census": {"order": LABELS, "reported_raw": REPORTED,
                   "reported_sizes": REPORTED_SIZES, "actual_east_sizes": sizes,
                   "panels": {name: {"json": panel["json"], "csv": panel["csv"]}
                              for name, panel in panels.items()},
                   "east_totals": totals, "raw_agrees": census_agrees},
        "controls": controls(panels, quote, canonical, vectors),
        "joint_prediction_passes": len(exact) == 1 and census_agrees,
        "elapsed_seconds": perf_counter() - started,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="ascii")
    print(json.dumps({key: result[key] for key in ("quote", "joint_prediction_passes",
                                                  "elapsed_seconds")}, indent=2))


if __name__ == "__main__":
    main()
