#!/usr/bin/env python3
"""A84 Tier1: literal raw-glyph sum modulo5 at original physical boundaries.

Two body16-only units: whole rows or original nonoverlapping row pairs.
Header-touched units omitted whole; ragged rows unpadded; stdlib only.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
OUT = Path(__file__).resolve().parents[1] / "results/tier1_row_parity_20261010"
TRIALS, SEED, HEADER = 199, 202610100084, 16
MODES = ("physical_rows", "original_row_pairs")
INPUTS = ("AGENTS.md", "notes/IDEAS.md", "data/research-map.json", "notes/SELECTION_PHASE.md",
          "data/derived/messages.json", "scripts/tier1_music.py", "scripts/tier1_cellular_rows.py")


def receipt(path):
    raw = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def geometry(message):
    lengths = tuple(map(len, message["rows"]))
    cells = {(row, col) for row, length in enumerate(lengths) for col in range(length)}
    owned, header_cells = set(), set()
    for index, trigram in enumerate(message["trigrams"]):
        coordinates = tuple(map(tuple, trigram["coordinates"]))
        assert len(coordinates) == 3 and len(set(coordinates)) == 3
        assert all(rc in cells and rc not in owned for rc in coordinates)
        owned.update(coordinates)
        if index < HEADER:
            header_cells.update(coordinates)
    assert owned == cells
    assert len(header_cells) == min(HEADER, len(message["trigrams"])) * 3
    touched = {row for row, _ in header_cells}
    row_units = []
    for row, length in enumerate(lengths):
        if row not in touched and length:
            row_units.append({"original_rows": [row], "coordinates": [(row, col) for col in range(length)]})
    pair_units = []
    for row in range(0, len(lengths) - 1, 2):
        if row not in touched and row + 1 not in touched and lengths[row] and lengths[row + 1]:
            pair_units.append({"original_rows": [row, row + 1],
                               "coordinates": [(r, col) for r in (row, row + 1) for col in range(lengths[r])]})
    return {"row_lengths": list(lengths), "header_cells": sorted(header_cells), "header_touched_rows": sorted(touched),
            "omitted_header_rows": len(touched), "omitted_header_pairs": sum(row in touched or row + 1 in touched for row in range(0, len(lengths) - 1, 2)),
            "unpaired_terminal_row": len(lengths) - 1 if len(lengths) % 2 else None,
            "empty_rows": [row for row, length in enumerate(lengths) if not length],
            "units": {MODES[0]: row_units, MODES[1]: pair_units}}


def reconstruct(message, permutation):
    cells = {}
    for trigram in message["trigrams"]:
        value = permutation[trigram["value"]]
        assert 0 <= value < 83
        digits = (value // 25, value // 5 % 5, value % 5)
        for rc, digit in zip(trigram["coordinates"], digits):
            rc = tuple(rc)
            assert rc not in cells
            cells[rc] = digit
    assert len(cells) == sum(map(len, message["rows"]))
    return cells


def unit_reading(unit, cells):
    digits = tuple(cells[tuple(rc)] for rc in unit["coordinates"])
    assert digits and all(0 <= digit <= 4 for digit in digits)
    residue = sum(digits) % 5
    expected_final = -sum(digits[:-1]) % 5
    assert (residue == 0) == (digits[-1] == expected_final)
    return {"original_rows": unit["original_rows"], "glyph_count": len(digits), "sum_mod5": residue,
            "last_glyph": digits[-1], "negative_previous_sum_mod5": expected_final, "closed": residue == 0}


def evaluate(named, geometries, permutation, details=False):
    readings = [reconstruct(message, permutation) for _, message in named]
    modes = []
    exact = []
    for mode in MODES:
        per_message = []
        for (name, _), prepared, cells in zip(named, geometries, readings):
            units = [unit_reading(unit, cells) for unit in prepared["units"][mode]]
            assert units, "Geometry eligibility must be checked before scoring"
            item = {"message": name, "closed": sum(unit["closed"] for unit in units), "denominator": len(units),
                    "glyph_count": sum(unit["glyph_count"] for unit in units)}
            if details:
                item["units"] = units
            per_message.append(item)
        closed = sum(row["closed"] for row in per_message)
        denominator = sum(row["denominator"] for row in per_message)
        fraction = Fraction(closed, denominator)
        modes.append({"mode": mode, "closed": closed, "denominator": denominator, "closing_fraction": float(fraction),
                      "glyph_count": sum(row["glyph_count"] for row in per_message), "per_message": per_message})
        exact.append(fraction)
    winning_index = max(range(2), key=lambda index: exact[index])
    return exact[winning_index], {"max_closing_fraction": float(exact[winning_index]), "winning_mode": MODES[winning_index], "modes": modes}


def synthetic_message():
    # Authored geometry with legal disjoint triangles and a short terminal row.
    lengths = (15, 15, 15, 15, 6, 6, 6, 6, 3)
    triples = []
    for row in range(0, 8, 2):
        for col in range(0, lengths[row], 3):
            triples.extend(([(row, col), (row + 1, col), (row, col + 1)],
                            [(row + 1, col + 1), (row, col + 2), (row + 1, col + 2)]))
    triples.append([(8, 0), (8, 1), (8, 2)])
    # First16 canonical owners need not equal the first48 row-major cells.
    order = list(range(12)) + list(range(20, 24)) + list(range(12, 20)) + list(range(24, 29))
    assert sorted(order) == list(range(29))
    trigrams = [{"coordinates": triples[index], "value": 33 if index == 28 else 0} for index in order]
    return {"rows": ["x" * length for length in lengths], "trigrams": trigrams}


def fixtures():
    parity_cases = 0
    for length in range(1, 5):
        for digits in itertools.product(range(5), repeat=length):
            assert (sum(digits) % 5 == 0) == (digits[-1] == -sum(digits[:-1]) % 5)
            parity_cases += 1
    message = synthetic_message()
    prepared = geometry(message)
    linear = {(row, col) for row, line in enumerate(message["rows"]) for col in range(len(line))}
    linear = set(sorted(linear)[:48])
    assert set(map(tuple, prepared["header_cells"])) != linear
    assert set(prepared["header_touched_rows"]) == set(range(6))
    assert {row for row, _ in linear} == set(range(4))
    assert [unit["original_rows"] for unit in prepared["units"][MODES[0]]] == [[6], [7], [8]]
    assert [len(unit["coordinates"]) for unit in prepared["units"][MODES[0]]] == [6, 6, 3]
    assert [unit["original_rows"] for unit in prepared["units"][MODES[1]]] == [[6, 7]]
    assert len(prepared["units"][MODES[1]][0]["coordinates"]) == 12
    assert prepared["unpaired_terminal_row"] == 8
    identity = tuple(range(83))
    cells = reconstruct(message, identity)
    assert [cells[8, col] for col in range(3)] == [1, 1, 3]
    last = unit_reading(prepared["units"][MODES[0]][-1], cells)
    assert last["closed"] and last["glyph_count"] == 3
    # Dropping its final glyph would turn this true closure into a nonclosure.
    assert (sum(cells[8, col] for col in range(2)) % 5) != 0
    before, actual = evaluate([("fixture", message)], [prepared], identity, True)
    changed = list(identity)
    changed[0], changed[1] = changed[1], changed[0]
    changed[33], changed[34] = changed[34], changed[33]
    after, null = evaluate([("fixture", message)], [prepared], changed, True)
    assert before == 1 and after == 0
    assert [row["denominator"] for row in actual["modes"]] == [3, 1]
    assert [row["denominator"] for row in null["modes"]] == [3, 1]
    for value in range(83):
        digits = (value // 25, value // 5 % 5, value % 5)
        assert 25 * digits[0] + 5 * digits[1] + digits[2] == value
    # Exact common permutation must apply to repeated labels at every position.
    assert len({cells[tuple(t["coordinates"][2])] for t in message["trigrams"] if t["value"] == 0}) == 1
    return {"stage": "before reading Eye packet", "exhaustive_parity_equivalence_cases": parity_cases,
            "all83_base5_roundtrips": "passed", "true_header_ownership_vs_linear48": "different exact masks/touched-row sets, passed",
            "original_pair_boundaries": "only original pair6+7 retained, passed",
            "ragged_terminal_all_glyphs": "retained three-glyph row closes; dropping last would fail, passed",
            "unpaired_terminal_pair_omission": "passed", "no_padding_no_joins": "passed",
            "fixed_denominators": [3, 1], "common83_reconstruction_noninvariance": "actual max1 vs permuted max0, fixed geometry"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT_DEFAULT)
    parser.add_argument("--nulls", type=int, default=TRIALS)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    assert args.nulls == TRIALS and args.seed == SEED
    start, root = time.monotonic(), args.root.resolve()
    matches = []
    for relative in ("notes/IDEAS.md", "data/research-map.json", "notes/SELECTION_PHASE.md"):
        for line_number, line in enumerate((root / relative).read_text(encoding="utf-8").splitlines(), 1):
            text = line.lower()
            if any(needle in text for needle in ("a84", "raw orientation digits", "numerical rows", "triangle row", "row endings", "row parity", "physical-row checksum")):
                matches.append({"path": relative, "line": line_number, "text": line})
    fixture_record = fixtures()
    print("Parity/ownership/original-pair/ragged/reconstruction fixtures passed; opening exact packet geometry now.", flush=True)
    packet = json.loads((root / "data/derived/messages.json").read_text(encoding="utf-8"))
    named = list(packet["messages"].items())
    assert len(named) == 9
    geometries = [geometry(message) for _, message in named]
    coverage = [{"message": name, "row_lengths": prepared["row_lengths"], "header_touched_rows": prepared["header_touched_rows"],
                 "unpaired_terminal_row": prepared["unpaired_terminal_row"], "empty_rows": prepared["empty_rows"],
                 "modes": {mode: {"denominator": len(prepared["units"][mode]),
                                  "unit_glyph_counts": [len(unit["coordinates"]) for unit in prepared["units"][mode]]}
                           for mode in MODES}}
                for (name, _), prepared in zip(named, geometries)]
    eligible = all(not prepared["empty_rows"] and all(prepared["units"][mode] for mode in MODES) for prepared in geometries)
    print(json.dumps({"geometry_preflight": "eligible" if eligible else "UNCLEAR", "message_unit_denominators": [
        [row["modes"][mode]["denominator"] for mode in MODES] for row in coverage]}), flush=True)
    for _, message in named:
        values = tuple(trigram["value"] for trigram in message["trigrams"])
        assert all(0 <= value < 83 for value in values)
        assert tuple(message["values"]) == values
        assert all(a != b for a, b in zip(values, values[1:]))
    generated = OUT / "generated"
    save(generated / "GEOMETRY.json", {"message_order": [name for name, _ in named], "geometry": geometries})
    actual, observed, nulls = None, None, []
    if eligible:
        observed, actual = evaluate(named, geometries, tuple(range(83)), True)
        rng = random.Random(args.seed)
        for trial in range(args.nulls):
            permutation = list(range(83))
            rng.shuffle(permutation)
            score, row = evaluate(named, geometries, permutation)
            assert [mode["denominator"] for mode in row["modes"]] == [mode["denominator"] for mode in actual["modes"]]
            nulls.append({"trial": trial + 1, "permutation": permutation, "score_exact": [score.numerator, score.denominator], **row})
        exceed = sum(Fraction(*row["score_exact"]) >= observed for row in nulls)
        p = (exceed + 1) / (len(nulls) + 1)
        status = "SIGNAL" if p <= 0.01 else "NOTHING"
    else:
        exceed, p, status = None, None, "UNCLEAR"
    save(generated / "ACTUAL_UNITS.json", actual)
    save(generated / "NULL_MENU.json", nulls)
    manifest = [receipt(generated / name) for name in ("GEOMETRY.json", "ACTUAL_UNITS.json", "NULL_MENU.json")]
    command = f'python scripts/tier1_row_parity.py --root "{root}" --nulls {args.nulls} --seed {args.seed}'
    inputs = {"screen": "A84", "owned_paths": ["scripts/tier1_row_parity.py", "results/tier1_row_parity_20261010/"],
              "read_allowlist": [receipt(root / relative) for relative in INPUTS], "script": receipt(Path(__file__)),
              "dependencies": ["Python standard library"],
              "helper_provenance": "Only named music/cellular-row definitions inspected for coordinate reconstruction; neither module imported nor main executed. Geometry/reconstruction implemented locally.",
              "generated_manifest": manifest, "regenerate": command, "seed": args.seed}
    save(OUT / "INPUTS.json", inputs)
    counts = "; ".join(f'{row["mode"]} {row["closed"]}/{row["denominator"]}={row["closing_fraction"]:.6f}' for row in actual["modes"]) if actual else "empty/ineligible geometry"
    line = f"A84 {status}: {counts}; max={float(observed) if observed is not None else None}; {exceed}/{len(nulls)} null maxima >= actual, p={p}."
    compact_actual = {**actual, "modes": [{**row, "per_message": [{key: value for key, value in item.items() if key != "units"} for item in row["per_message"]]} for row in actual["modes"]]} if actual else None
    result = {"screen": "A84", "result": status, "numerical_line": line,
              "hypothesis": "Literal raw physical-row or original-pair final glyph is a mod5 check digit",
              "duplicate_preflight": {"matches": matches, "conclusion": "Historical SELECTION_PHASE tests numerical triangle-row features and explicitly excludes raw orientation digits as a second alphabet; A84 tests their literal physical-row sum modulo5."},
              "method": {"modes": list(MODES), "complete_primary_menu_count": 2, "header": "First16 canonical trigram owners, exactly48 owned physical cells, not a linear48-glyph trim",
                         "whole_unit_omission": "Omit any entire row/unit touched by any removed header glyph; mask determined by occurrence indices and exact original coordinates",
                         "physical_rows": "Each retained original physical row, all existing cells including ragged final row; no padding/dropping final glyph or message join",
                         "original_row_pairs": "Original nonoverlapping pairs0+1,2+3,...; omit whole pair if either row touched; original unpaired terminal row omitted only in pair mode",
                         "digits": "Fixed canonical label base5 digits(v//25,v//5%5,v%5) at each trigram's exact original coordinate order; literal0..4 only",
                         "closure": "sum(all unit glyphs) mod5==0, exactly equivalent to last==-sum(previous) mod5",
                         "aggregation": "Pooled closing-unit fraction in each mode; per-message counts diagnostic only",
                         "primary": "Maximum of the two fractions, exact rational comparison",
                         "null": "199 common uniform label0..82 permutations applied to original trigram labels then reconstructed as raw digits everywhere. Same geometry/ownership/units, preserving labels' equality/shared headers/no adjacent repeats/range/lengths",
                         "null_denominator": "Every mode/message denominator fixed by geometry before values, with no geometry change in controls",
                         "eligibility": "Require at least one unit per message in each fixed mode and no empty original physical rows; otherwise UNCLEAR without null/scoring",
                         "ties_p": "Conservative exact >= comparisons, add-one p=(1+exceed)/(1+199)",
                         "no_extra_menu": "No offsets/moduli/digit permutations/first-symbol checks/directions/subsets/parameter slices"},
              "fixtures": fixture_record, "coverage_before_values": coverage, "geometry_eligible": eligible,
              "actual": compact_actual, "observed_exact": [observed.numerator, observed.denominator] if observed is not None else None,
              "nulls": len(nulls), "seed": args.seed, "exceedances": exceed, "p_add_one": p,
              "seconds": time.monotonic() - start, "script": receipt(Path(__file__)), "inputs_receipt": receipt(OUT / "INPUTS.json"),
              "generated_manifest": manifest, "regenerate": command,
              "limitations": ["All nine public messages already exposed; this is neither fresh held-out validation nor a recovery run.",
                              "Physical boundaries may be presentational wrapping; no author-defined parity instruction is claimed.",
                              "This tests exactly the two literal raw-digit body16 units, not CRCs, arbitrary check digits, numerical label sums, other moduli/alphabets or a checksum family exclusion.",
                              "Shared/equal units and other dependencies are retained; units are not asserted independent, and significance uses the complete common-label menu null.",
                              "No freeze, independent review, map entry, key fitting or Tier2 claim."]}
    save(OUT / "RESULT.json", result)
    print(line, flush=True)
    print(json.dumps({"seconds": result["seconds"]}), flush=True)


if __name__ == "__main__":
    main()
