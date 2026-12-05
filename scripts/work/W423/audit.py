"""Compare all nine named carriers with one fixed physical reading and frame."""

import csv
import hashlib
import json
import sys
from itertools import zip_longest
from time import perf_counter

from sources import INPUT, OMITTED, OUTPUT, PANEL_SIZES, ROOT, file_pin, load_sources


sys.path.insert(0, str(ROOT / "scripts"))
from corpus import triangles


MESSAGES = ROOT / "data/derived/messages.json"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"


def stored_carriers():
    payload = json.loads(MESSAGES.read_bytes())
    assert payload["orientation_labels"] == ["center", "up", "right", "down", "left"]
    panels = payload["messages"]
    assert tuple(panels) == tuple(PANEL_SIZES)
    sequences = {name: [] for name in PANEL_SIZES}
    with TRIGRAMS.open(encoding="ascii", newline="") as handle:
        for record in csv.DictReader(handle):
            seq = sequences[record["message"]]
            assert int(record["index"]) == len(seq)
            seq.append({
                "value": int(record["value"]), "row_pair": int(record["row_pair"]),
                "type": record["type"], "digits": list(map(int, record["digits_base5"])),
            })
    for engine_id, (name, panel) in enumerate(panels.items()):
        assert panel["engine_id"] == engine_id and len(sequences[name]) * 3 == PANEL_SIZES[name]
        assert panel["values"] == [entry["value"] for entry in sequences[name]]
        assert len(panel["trigrams"]) == len(sequences[name])
        for record, physical in zip(sequences[name], panel["trigrams"]):
            assert record == {key: physical[key] for key in record}
        assert panel["trigrams"] == triangles(panel["rows"])
    return panels, sequences


def cell_differences(candidate, reference):
    differences = []
    for row_index, (lhs, rhs) in enumerate(zip_longest(candidate, reference, fillvalue=())):
        for col, (actual, expected) in enumerate(zip_longest(lhs, rhs)):
            if actual != expected:
                differences.append({"row": row_index, "col": col, "x2": 2 * col + row_index % 2,
                                    "candidate": actual, "reference": expected})
    return differences


def sequence_differences(actual, expected, coord_source):
    mismatches = []
    for index, (lhs, rhs) in enumerate(zip_longest(actual, expected)):
        if lhs != rhs:
            coordinates = coord_source[index]["coordinates"] if index < len(coord_source) else None
            mismatches.append({"raw_index": index, "candidate": lhs, "reference": rhs,
                               "coordinates": coordinates})
    return mismatches


def physical_controls(rows, reference, coord_source):
    swapped = [rows[1], rows[0], *rows[2:]]
    transposed = [tuple({1: 2, 2: 1}.get(cell, cell) for cell in row) for row in rows]
    deleted = [rows[0][1:], *rows[1:]]
    audit = {}
    for label, candidate in (
        ("unchanged", rows), ("swapped_rows_0_1", swapped),
        ("transposed_labels_1_2", transposed), ("deleted_cell_0_0", deleted),
    ):
        cell_diffs = cell_differences(candidate, rows)
        outcome = {"row_counts": list(map(len, candidate)), "cell_differences": len(cell_diffs),
                   "first_cell_difference": next(iter(cell_diffs), None)}
        try:
            packed = triangles(candidate)
        except ValueError as exc:
            outcome["geometry_error"] = str(exc)
        else:
            diff = sequence_differences([tri["value"] for tri in packed], reference, coord_source)
            outcome.update(trigram_differences=len(diff), first_trigram_difference=next(iter(diff), None))
        audit[label] = outcome
    return audit


def compare_quote(full, quote, geometry):
    raw = bytes(value + 32 for value in full)
    first = next((index for index, pair in enumerate(zip_longest(raw, quote))
                  if pair[0] != pair[1]), None)
    restored = bytes(char for index, char in enumerate(raw) if index not in OMITTED)
    gap = [
        {"raw_index": index, "hex": raw[index:index + 1].hex(), "value": full[index],
         "coordinates": geometry[index]["coordinates"], "digits": geometry[index]["digits"]}
        for index in OMITTED
    ]
    anchors = all(cell["value"] == value and cell["coordinates"] == [list(p) for p in coordinates]
                  for cell, (value, coordinates) in zip(gap, OMITTED.values()))
    return {
        "raw_length": len(raw), "quote_length": len(quote), "literal_match": raw == quote,
        "first_literal_difference": first,
        "first_literal_bytes_hex": [raw[first:first + 1].hex(), quote[first:first + 1].hex()]
        if first is not None else None,
        "fixed_pair": gap, "fixed_pair_expected": anchors,
        "anchor_is_AQI": raw[58:61] == quote[58:61] == b"AQI",
        "prefix_equal": raw[:61] == quote[:61], "suffix_equal": raw[63:] == quote[61:],
        "fixed_pair_match": restored == quote, "quote_hex": quote.hex(), "full_e1_hex": raw.hex(),
    }


def main():
    started = perf_counter()
    chinese, worked_example, korean, korean_prefix, quote = load_sources()
    panels, csv_panels = stored_carriers()
    outcomes = {}
    geometries = {}
    for name in PANEL_SIZES:
        rows = chinese[name]
        reference = panels[name]
        physical_diff = cell_differences(rows, reference["rows"])
        outcome = {
            "published_pattern": len(outcomes) + 1, "raw_pupils": sum(map(len, rows)),
            "row_counts": list(map(len, rows)), "cell_differences": physical_diff,
            "row_sha256": hashlib.sha256(b"\n".join(bytes(row) for row in rows)).hexdigest(),
            "korean_vs_csv": sequence_differences(korean[name], reference["values"], reference["trigrams"]),
        }
        try:
            geometry = triangles(rows)
        except ValueError as exc:
            outcome["geometry_error"] = str(exc)
        else:
            geometries[name] = geometry
            values = [entry["value"] for entry in geometry]
            outcome["raw_trigrams"] = len(geometry)
            outcome["trigram_sha256"] = hashlib.sha256(bytes(values)).hexdigest()
            outcome["chinese_vs_korean"] = sequence_differences(values, korean[name], geometry)
            outcome["chinese_vs_csv"] = sequence_differences(values, reference["values"], geometry)
            outcome["csv_entry_differences"] = sum(
                left != right for left, right in zip_longest(
                    [{key: entry[key] for key in ("value", "row_pair", "type", "digits")} for entry in geometry],
                    csv_panels[name],
                )
            )
        outcomes[name] = outcome

    e1 = geometries.get("east1")
    e5 = geometries.get("east5")
    quotation = compare_quote([entry["value"] for entry in e1], quote, e1) if e1 else None
    controls = physical_controls(chinese["east1"], panels["east1"]["values"], panels["east1"]["trigrams"])
    sensitivity_passes = (
        controls["unchanged"]["cell_differences"] == controls["unchanged"].get("trigram_differences") == 0
        and all(control["cell_differences"] > 0
                and ("geometry_error" in control or control.get("trigram_differences", 0) > 0)
                for label, control in controls.items() if label != "unchanged")
    )
    match = all(
        "geometry_error" not in row and not any(row[key] for key in (
            "cell_differences", "korean_vs_csv", "chinese_vs_korean", "chinese_vs_csv", "csv_entry_differences",
        ))
        for row in outcomes.values()
    )
    named_inputs = [
        *(INPUT / name for name in ("archived-bilibili.html", "jina-read.txt", "jina-opus.txt",
                                   "korean.md", "korean-tree.json", "seq.json", "dcinside.html")),
        MESSAGES, TRIGRAMS, ROOT / "notes/gather/GATHER_2248.md",
        ROOT / "results/work/W406/follow_up.json",
    ]
    receipt = {
        "inputs": {str(path.relative_to(ROOT)): file_pin(path) for path in named_inputs},
        "menu": {"panel_mapping": 1, "row_and_trigram_convention": 1, "framing": "raw",
                 "canonical_panels": len(outcomes), "E1_sensitivity_cases": len(controls) - 1},
        "panel_order": list(PANEL_SIZES), "panels": outcomes, "all_comparable_match": match,
        "scoped_same_carrier": (
            match and sensitivity_passes and quotation is not None
            and all(quotation[key] for key in ("fixed_pair_match", "fixed_pair_expected",
                                               "anchor_is_AQI", "prefix_equal", "suffix_equal"))
            and not quotation["literal_match"]
        ),
        "korean_printed_e1_prefix": korean_prefix,
        "korean_printed_e1_prefix_matches_chinese": (
            e1 is not None and [entry["value"] for entry in e1[:len(korean_prefix)]] == korean_prefix
        ),
        "chinese_printed_e5_example": worked_example,
        "chinese_printed_e5_example_matches_conversion": (
            e5 is not None and [entry["value"] for entry in e5[:len(worked_example)]] == worked_example
        ),
        "e1_quote": quotation, "controls": controls, "seconds": perf_counter() - started,
    }
    (OUTPUT / "audit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"inputs", "panels"}}, indent=2))


if __name__ == "__main__":
    main()
