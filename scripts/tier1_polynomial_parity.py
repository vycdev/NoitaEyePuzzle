#!/usr/bin/env python3
"""A86 Tier1: two shared nonzero polynomial zeros in literal GF83 blocks.

Original complete numerical row-pair blocks, all/full-unit body16, roots1..82.
No reversal menu, unknown numeric key, fields/moduli/weight fits; stdlib only.
"""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
OUT = Path(__file__).resolve().parents[1] / "results/tier1_polynomial_parity_20261010"
PRIME, HEADER, TRIALS, SEED = 83, 16, 199, 202610100086
FRAMES = ("all_original_units", "whole_unit_body16")
ROOT_PAIRS = tuple(itertools.combinations(range(1, PRIME), 2))
INPUT_PATHS = ("AGENTS.md", "notes/IDEAS.md", "data/research-map.json", "notes/SELECTION_PHASE.md",
               "data/derived/messages.json", "scripts/tier1_row_parity.py", "scripts/tier1_music.py")


def receipt(path):
    raw = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def horner(coefficients, root):
    value = 0
    for coefficient in reversed(coefficients):
        value = (value * root + coefficient) % PRIME
    return value


def roots(coefficients):
    return tuple(root for root in range(1, PRIME) if horner(coefficients, root) == 0)


def best_root_pair(root_sets, denominator):
    assert denominator > 0 and denominator == len(root_sets)
    counts = Counter(pair for root_set in root_sets for pair in itertools.combinations(root_set, 2))
    closed = max(counts.values(), default=0)
    pair = min(pair for pair, count in counts.items() if count == closed) if closed else ROOT_PAIRS[0]
    # Sparse counting is exactly the full3321 menu: omitted pairs have count0.
    assert len(ROOT_PAIRS) == 3321 and pair in ROOT_PAIRS
    return Fraction(closed, denominator), pair, closed, counts


def geometry(message):
    lengths = tuple(map(len, message["rows"]))
    physical_cells = {(row, col) for row, length in enumerate(lengths) for col in range(length)}
    owned = set()
    grouped = {pair: [] for pair in range((len(lengths) + 1) // 2)}
    for index, trigram in enumerate(message["trigrams"]):
        coordinates = tuple(map(tuple, trigram["coordinates"]))
        assert len(coordinates) == 3 and len(set(coordinates)) == 3
        assert all(rc in physical_cells and rc not in owned for rc in coordinates)
        pair_ids = {row // 2 for row, _ in coordinates}
        assert len(pair_ids) == 1, "A trigram cannot span original row-pair boundaries"
        owned.update(coordinates)
        grouped[next(iter(pair_ids))].append(index)
    assert owned == physical_cells
    units = []
    for pair, indices in grouped.items():
        rows = [2 * pair, 2 * pair + 1]
        complete_pair = rows[-1] < len(lengths)
        pair_cells = {rc for rc in physical_cells if rc[0] // 2 == pair}
        unit_cells = {tuple(rc) for index in indices for rc in message["trigrams"][index]["coordinates"]}
        assert pair_cells == unit_cells
        count = len(indices)
        eligible = complete_pair and 3 <= count <= 82
        units.append({"original_pair_index": pair, "original_rows": rows if complete_pair else rows[:1],
                      "canonical_indices": indices, "coefficient_count": count,
                      "raw_row_lengths": [lengths[row] for row in rows if row < len(lengths)],
                      "complete_pair": complete_pair, "eligible": eligible,
                      "header_touched": any(index < HEADER for index in indices),
                      "reason_if_ineligible": None if eligible else ("unpaired terminal raw row" if not complete_pair else "coefficient count outside3..82")})
    framed = {FRAMES[0]: [index for index, unit in enumerate(units) if unit["eligible"]],
              FRAMES[1]: [index for index, unit in enumerate(units) if unit["eligible"] and not unit["header_touched"]]}
    return {"row_lengths": list(lengths), "units": units, "frame_unit_indices": framed}


def evaluate(named, geometries, permutation, retain=False):
    unit_roots = []
    for (name, message), prepared in zip(named, geometries):
        for index, unit in enumerate(prepared["units"]):
            if unit["eligible"]:
                coefficients = tuple(permutation[message["trigrams"][j]["value"]] for j in unit["canonical_indices"])
                root_set = roots(coefficients)
                unit_roots.append({"message": name, "unit_index": index, "roots": root_set,
                                   "coefficient_count": len(coefficients), "header_touched": unit["header_touched"],
                                   "zero_polynomial": not any(coefficients)})
    profiles = []
    exact_scores = []
    for frame in FRAMES:
        selected = [unit for unit in unit_roots if frame == FRAMES[0] or not unit["header_touched"]]
        fraction, pair, count, pair_counts = best_root_pair([unit["roots"] for unit in selected], len(selected))
        per_message = []
        for name, _ in named:
            local = [unit for unit in selected if unit["message"] == name]
            assert local
            per_message.append({"message": name, "closed": sum(pair[0] in unit["roots"] and pair[1] in unit["roots"] for unit in local),
                                "denominator": len(local)})
        profiles.append({"frame": frame, "best_pair": list(pair), "closed": count, "denominator": len(selected),
                         "closing_fraction": float(fraction), "per_message": per_message,
                         "root_pairs_with_at_least_one_close": len(pair_counts),
                         "searched_root_pairs": len(ROOT_PAIRS), "zero_polynomial_blocks": sum(unit["zero_polynomial"] for unit in selected)})
        exact_scores.append(fraction)
    selected_frame = max(range(2), key=lambda index: exact_scores[index])
    result = {"max_closing_fraction": float(exact_scores[selected_frame]), "winning_frame": FRAMES[selected_frame],
              "winning_pair": profiles[selected_frame]["best_pair"], "frames": profiles}
    if retain:
        result["unit_roots"] = unit_roots
    return exact_scores[selected_frame], result


def multiply(left, right):
    output = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            output[i + j] = (output[i + j] + a * b) % PRIME
    return tuple(output)


def geometry_fixture_message():
    lengths = (30, 30, 12, 9, 3, 6)
    triples = []
    for row in range(0, len(lengths), 2):
        cells = [(r, col) for r in (row, row + 1) for col in range(lengths[r])]
        assert len(cells) % 3 == 0
        triples.extend([cells[index:index + 3] for index in range(0, len(cells), 3)])
    order = list(range(15)) + [20] + list(range(15, 20)) + list(range(21, 30))
    assert sorted(order) == list(range(30))
    return {"rows": ["x" * length for length in lengths],
            "trigrams": [{"coordinates": triples[index], "value": index} for index in order]}


def fixtures():
    assert len(ROOT_PAIRS) == 3321 and 0 not in {root for pair in ROOT_PAIRS for root in pair}
    assert all(root * pow(root, -1, PRIME) % PRIME == 1 and pow(root, PRIME - 1, PRIME) == 1 for root in range(1, PRIME))
    rng = random.Random(SEED + 1)
    direct_checks, reversal_checks = 0, 0
    samples = [(), (0,), (0, 0, 0), (14, 74, 1), (82, 0, 1)]
    samples.extend(tuple(rng.randrange(PRIME) for _ in range(length)) for length in range(1, 17) for _ in range(5))
    for coefficients in samples:
        for root in range(PRIME):
            direct = sum(coefficient * pow(root, index, PRIME) for index, coefficient in enumerate(coefficients)) % PRIME
            assert horner(coefficients, root) == direct
            direct_checks += 1
        if coefficients:
            reversed_coefficients = coefficients[::-1]
            assert set(roots(reversed_coefficients)) == {pow(root, -1, PRIME) for root in roots(coefficients)}
            for root in range(1, PRIME):
                assert horner(reversed_coefficients, root) == pow(root, len(coefficients) - 1, PRIME) * horner(coefficients, pow(root, -1, PRIME)) % PRIME
                reversal_checks += 1
    generator = multiply((-2 % PRIME, 1), (-7 % PRIME, 1))
    assert generator == (14, 74, 1) and roots(generator) == (2, 7)
    blocks = [generator]
    for length in range(3, 18):
        for _ in range(6):
            cofactor = tuple(rng.randrange(PRIME) for _ in range(length - 1)) + (1,)
            block = multiply(generator, cofactor)
            assert 2 in roots(block) and 7 in roots(block)
            blocks.append(block)
    planted, pair, count, _ = best_root_pair([roots(block) for block in blocks], len(blocks))
    assert planted == 1 and pair == (2, 7) and count == 91
    matched = []
    for _ in range(19):
        permutation = list(range(PRIME))
        rng.shuffle(permutation)
        value, _, _, _ = best_root_pair([roots(tuple(permutation[c] for c in block)) for block in blocks], len(blocks))
        matched.append(value)
    assert all(value < planted for value in matched)
    message = geometry_fixture_message()
    prepared = geometry(message)
    assert [unit["coefficient_count"] for unit in prepared["units"]] == [20, 7, 3]
    assert [unit["raw_row_lengths"] for unit in prepared["units"]] == [[30, 30], [12, 9], [3, 6]]
    assert prepared["frame_unit_indices"] == {FRAMES[0]: [0, 1, 2], FRAMES[1]: [2]}
    # First16 touches a second unit once; none of that unit is partially kept.
    assert prepared["units"][0]["header_touched"] and prepared["units"][1]["header_touched"]
    assert prepared["units"][1]["canonical_indices"] == [15, 21, 22, 23, 24, 25, 26]
    assert prepared["units"][2]["canonical_indices"] == [27, 28, 29]
    capacity = {"rows": ["x" * 126, "x" * 123],
                "trigrams": [{"coordinates": [(row, col) for row, col in [(0, j), (0, j + 1), (0, j + 2)]], "value": 0} for j in range(0, 126, 3)] +
                             [{"coordinates": [(1, j), (1, j + 1), (1, j + 2)], "value": 0} for j in range(0, 123, 3)]}
    cap_geometry = geometry(capacity)
    assert cap_geometry["units"][0]["coefficient_count"] == 83 and not cap_geometry["units"][0]["eligible"]
    assert not cap_geometry["frame_unit_indices"][FRAMES[0]]
    return {"stage": "before reading Eye packet", "all82_field_inverse_checks": "passed",
            "direct_power_vs_Horner_checks": direct_checks, "reversal_polynomial_identity_checks": reversal_checks,
            "known_generator": {"coefficients_low_degree_first": list(generator), "nonzero_roots": [2, 7]},
            "planted_blocks": len(blocks), "planted_closing_fraction": float(planted), "matched_common_label_fixture_controls": 19,
            "fixture_control_max": float(max(matched)), "fixture_exceedances": 0, "fixture_seed": SEED + 1,
            "fixture_caution": "Synthetic known parity detected against a small matched-label control; not a blind key recovery or fresh Eye validation",
            "whole_header_unit_omission": "canonical index15 touches second unit; both first/second omitted whole, passed",
            "canonical_order_ragged_pairs_no_padding": "20/7/3 coefficients from row lengths30+30,12+9,3+6; passed",
            "capacity_and_empty_geometry_UNKNOWN": "83-coefficient block ineligible, no fabricated zero winner; passed"}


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
        for number, line in enumerate((root / relative).read_text(encoding="utf-8").splitlines(), 1):
            if any(needle in line.lower() for needle in ("a86", "polynomial parity", "two-root", "numerical rows", "numerical row", "alternating sum", "raw orientation digits")):
                matches.append({"path": relative, "line": number, "text": line})
    fixture_record = fixtures()
    print("Horner/power, generator parity/control, reversal and whole-unit/ragged/capacity fixtures passed; opening exact packet geometry now.", flush=True)
    packet = json.loads((root / "data/derived/messages.json").read_text(encoding="utf-8"))
    named = list(packet["messages"].items())
    assert len(named) == 9
    geometries = [geometry(message) for _, message in named]
    coverage = [{"message": name, "row_lengths": prepared["row_lengths"],
                 "original_units": len(prepared["units"]), "coefficient_lengths": [unit["coefficient_count"] for unit in prepared["units"]],
                 "header_touched_units": [index for index, unit in enumerate(prepared["units"]) if unit["header_touched"]],
                 "ineligible_units": [unit for unit in prepared["units"] if not unit["eligible"]],
                 "frame_denominators": {frame: len(prepared["frame_unit_indices"][frame]) for frame in FRAMES}}
                for (name, _), prepared in zip(named, geometries)]
    eligible = all(prepared["frame_unit_indices"][frame] for prepared in geometries for frame in FRAMES)
    print(json.dumps({"geometry_preflight": "eligible" if eligible else "UNCLEAR",
                      "message_frame_denominators": [list(row["frame_denominators"].values()) for row in coverage]}), flush=True)
    for _, message in named:
        values = tuple(trigram["value"] for trigram in message["trigrams"])
        assert values == tuple(message["values"])
        assert all(0 <= value < PRIME for value in values)
        assert all(a != b for a, b in zip(values, values[1:]))
    generated = OUT / "generated"
    save(generated / "GEOMETRY.json", {"message_order": [name for name, _ in named], "geometry": geometries})
    observed, actual, nulls = None, None, []
    if eligible:
        observed, actual = evaluate(named, geometries, tuple(range(PRIME)), True)
        rng = random.Random(args.seed)
        for trial in range(args.nulls):
            permutation = list(range(PRIME))
            rng.shuffle(permutation)
            score, profile = evaluate(named, geometries, permutation, True)
            assert [frame["denominator"] for frame in profile["frames"]] == [frame["denominator"] for frame in actual["frames"]]
            nulls.append({"trial": trial + 1, "permutation": permutation,
                          "score_exact": [score.numerator, score.denominator], **profile})
            if (trial + 1) % 40 == 0:
                print(f"null {trial + 1}/{args.nulls}", flush=True)
        exceed = sum(Fraction(*row["score_exact"]) >= observed for row in nulls)
        p = (exceed + 1) / (len(nulls) + 1)
        status = "SIGNAL" if p <= 0.01 else "NOTHING"
    else:
        exceed, p, status = None, None, "UNCLEAR"
    save(generated / "ACTUAL_ROOTS.json", actual)
    save(generated / "NULL_MENU.json", nulls)
    manifest = [receipt(generated / name) for name in ("GEOMETRY.json", "ACTUAL_ROOTS.json", "NULL_MENU.json")]
    command = f'python scripts/tier1_polynomial_parity.py --root "{root}" --nulls {args.nulls} --seed {args.seed}'
    inputs = {"screen": "A86", "owned_paths": ["scripts/tier1_polynomial_parity.py", "results/tier1_polynomial_parity_20261010/"],
              "read_allowlist": [receipt(root / relative) for relative in INPUT_PATHS], "script": receipt(Path(__file__)),
              "dependencies": ["Python standard library"], "source": "Experimental stated mathematical hypothesis; no external source/author or source novelty claim",
              "helpers": "Named row-parity/music geometry definitions inspected only; no module import/main/helper statistical evaluation executed",
              "generated_manifest": manifest, "regenerate": command, "seed": args.seed}
    save(OUT / "INPUTS.json", inputs)
    chosen = next(frame for frame in actual["frames"] if frame["frame"] == actual["winning_frame"]) if actual else None
    counts = f'pair{actual["winning_pair"]},frame={actual["winning_frame"]},{chosen["closed"]}/{chosen["denominator"]}={float(observed):.6f}' if actual else "empty/ineligible geometry"
    line = f"A86 {status}: 2 framings x3321 root pairs; {counts}; {exceed}/{len(nulls)} null maxima >= actual, p={p}."
    compact_actual = {key: value for key, value in actual.items() if key != "unit_roots"} if actual else None
    result = {"screen": "A86", "result": status, "numerical_line": line,
              "hypothesis": "Original numerical physical-row-pair blocks have at least two shared nonzero polynomial roots over literal GF83 labels",
              "duplicate_preflight": {"matches": matches,
                                     "conclusion": "Historical numerical sums and alternating sums include roots1 and82 marginally; no exact full nonzero joint two-root parity menu found. A84 tests literal raw orientation sums modulo5 instead.",
                                     "scope": "A new joint-root screen, no literature novelty or family exclusion claimed"},
              "method": {"field": "GF83, literal coefficients0..82", "polynomial": "P(z)=sum(c_i*z^i) mod83, canonical first label is constant coefficient; Horner from final coefficient to first",
                         "roots": "All z1..82; zero excluded", "root_pairs": len(ROOT_PAIRS), "framings": list(FRAMES), "complete_primary_menu_count": 2 * len(ROOT_PAIRS),
                         "units": "All original numerical trigrams within exact raw-row pair0+1,2+3,..., preserving their original canonical index order; complete physical pair cells covered exactly",
                         "capacity": "Only complete blocks with3..82 coefficients; excluded blocks retain UNKNOWN/ineligible status in geometry receipt",
                         "header": "Full-unit body16 excludes any whole block with any original canonical coefficient index0..15; no partial trim/padding/reordering/join",
                         "score": "Closing fraction pooled over eligible complete units simultaneously zero at both distinct roots. Maximize over both framings and all3321 root pairs",
                         "sparse_implementation": "Count each unit's unordered root-set pairs; unrecorded pairs have count0. This exactly covers all3321 pairs per frame, not a filtered search",
                         "reversal": "For n coefficients, reversed P(z)=z^(n-1)*P(z^-1); complete nonzero root-pair menu is invariant, so no direction menu",
                         "null": "199 common uniform label permutations0..82 across all nine messages; same unit/geometry/header/capacity and entire root-pair/frame menu; equality/shared starts/no adjacent repeats/length/range preserved",
                         "ties_p": "Exact Fraction >= comparison of whole-menu maxima, add-one p=(1+exceed)/(1+199)",
                         "geometry_gate": "At least one eligible unit in EVERY message and frame before values; otherwise UNCLEAR with0 nulls, no invented zero winner",
                         "no_extensions": "No extra field/modulus/root spacing/weights/directions/symbol assignments/parameter slices"},
              "fixtures": fixture_record, "coverage_before_values": coverage, "geometry_eligible": eligible,
              "actual": compact_actual, "observed_exact": [observed.numerator, observed.denominator] if observed is not None else None,
              "nulls": len(nulls), "seed": args.seed, "exceedances": exceed, "p_add_one": p,
              "seconds": time.monotonic() - start, "script": receipt(Path(__file__)), "inputs_receipt": receipt(OUT / "INPUTS.json"),
              "generated_manifest": manifest, "regenerate": command,
              "limitations": ["All nine public messages already exposed; no fresh holdout, decoder or unknown-key recovery.",
                              "Two shared roots are compatible with an error-correcting parity layer but do not identify a Reed-Solomon code or author-defined message boundary.",
                              "This finite literal GF83 coefficient/block menu does not test all Reed-Solomon codes, unknown numeric relabelings, encrypted parity or other fields/weights/framing.",
                              "Known repeated/shared units and dependencies remain in controls; units are not asserted independent.",
                              "Synthetic planted polynomial parity is a method sanity check, not fresh Eye validation or a recovery gate.",
                              "No additional settings after answers, freeze, reviewer, map entry or Tier2 claim."]}
    save(OUT / "RESULT.json", result)
    print(line, flush=True)
    print(json.dumps({"seconds": result["seconds"]}), flush=True)


if __name__ == "__main__":
    main()
