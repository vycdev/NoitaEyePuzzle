#!/usr/bin/env python3
"""A47 Tier1: fixed norm5 Gaussian trigram sums modulo factors10+-i.

Exact named input files only. No arbitrary modulus, numeric substitution,
digit-order, prefix-trie or source-content search. Standard library only.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import time


PRIME = 101
LABELS = 83
TRIALS = 199
SEED = 202610100047
BASES = ((2, 1), (2, -1), (1, 2), (1, -2))
DIGITS = ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0))
FRAMES = (("full_canonical_message", 0), ("marker_only_trim1", 1), ("header16_body", 16))
ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")


def mul(a, b):
    return a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]


def transformed_digits(reflect: bool, rotations: int):
    result = []
    for x, y in DIGITS:
        if reflect:
            y = -y
        for _ in range(rotations):
            x, y = -y, x
        result.append((x, y))
    return tuple(result)


def point(value: int, base, digit_bank):
    z = (0, 0)
    for d in (value // 25, (value // 5) % 5, value % 5):
        x, y = mul(z, base)
        dx, dy = digit_bank[d]
        z = x + dx, y + dy
    return z


def residue(z, factor_sign: int) -> int:
    return (z[0] - 10 * factor_sign * z[1]) % PRIME


def divisible_direct(z, factor_sign: int) -> bool:
    # Multiply by the conjugate of10+s*i, denominator101.
    x, y = z
    return (10 * x + factor_sign * y) % PRIME == 0 and (10 * y - factor_sign * x) % PRIME == 0


def receipt(path: Path) -> dict:
    b = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(b),
            "sha256": hashlib.sha256(b).hexdigest()}


def save(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def books_and_checks() -> tuple[list[dict], list[dict], dict]:
    assert mul((10, 1), (10, -1)) == (101, 0)
    for base in BASES:
        assert base[0] ** 2 + base[1] ** 2 == 5
    digit_banks = [transformed_digits(reflect, rotations)
                   for reflect in (False, True) for rotations in range(4)]
    assert len(set(digit_banks)) == 8
    for sign in (-1, 1):
        for x in range(PRIME):
            for y in range(PRIME):
                assert divisible_direct((x, y), sign) == (residue((x, y), sign) == 0)
    raw = []
    unique = []
    indices = {}
    checked = 0
    ordinary_witnesses = []
    for base in BASES:
        for reflect in (False, True):
            for rotations in range(4):
                bank = transformed_digits(reflect, rotations)
                points = [point(v, base, bank) for v in range(LABELS)]
                for sign in (-1, 1):
                    values = tuple(residue(z, sign) for z in points)
                    assert values[0] == 0 and values[1] != 0
                    # An affine ordinary-label recoding must have offset0
                    # because w(0)=0, and scale w(1). These units disprove it.
                    assert values[2] != 2 * values[1] % PRIME
                    normalization = pow(values[1], -1, PRIME)
                    normalized = tuple(v * normalization % PRIME for v in values)
                    if normalized not in indices:
                        index = len(unique)
                        indices[normalized] = index
                        unique.append({"id": index, "normalized_residue_book": normalized, "raw_members": []})
                    index = indices[normalized]
                    row = {"id": len(raw), "base": base,
                           "D4": {"reflect_imaginary_axis_sign": reflect, "quarter_turns": rotations},
                           "factor": [10, sign], "original_direction_digits": bank,
                           "Gaussian_trigram_book": points, "residue_book": values,
                           "nonzero_normalizing_scale": normalization,
                           "effective_zero_test_book": index}
                    raw.append(row)
                    unique[index]["raw_members"].append(row["id"])
                    ordinary_witnesses.append({"raw_id": row["id"], "w0": values[0], "w1": values[1], "w2": values[2],
                                               "ordinary_linear_prediction_w2": 2 * values[1] % PRIME})
                    for v, z in enumerate(points):
                        assert divisible_direct(z, sign) == (values[v] == 0)
                        # Explicit literal factor quotient re-encoding where
                        # divisible; no fitted residue interpretation.
                        if divisible_direct(z, sign):
                            q = ((10 * z[0] + sign * z[1]) // PRIME,
                                 (10 * z[1] - sign * z[0]) // PRIME)
                            assert mul(q, (10, sign)) == z
                        checked += 1
    assert len(raw) == 4 * 8 * 2
    assert len(unique) == 8
    for row in raw:
        target = unique[row["effective_zero_test_book"]]["normalized_residue_book"]
        assert all(v * row["nonzero_normalizing_scale"] % PRIME == w
                   for v, w in zip(row["residue_book"], target))
    return raw, unique, {
        "norms": "All four bases have norm5; (10+i)(10-i)=101",
        "projection_vs_literal_division": "20402 grid cases agree for both factors, plus5312 source-fixed trigram projections/quotient checks",
        "D4": "Eight distinct direction banks from reflection then quarter-turns; centre0 fixed",
        "algebraic_zero_test_deduplication": "64 nominal base/D4/factor books reduce exactly to8 books up to nonzero F101 scale; every entry checked",
        "ordinary_sum_distinction": "Every book hasw(0)=0 butw(2)!=2w(1); none is an affine/scalar recoding of ordinary labels across all83 values",
        "ordinary_distinction_witnesses": ordinary_witnesses,
        "scope": "Source-fixed algebra/implementation checks before Eye scoring, not independent Eye validation",
    }


def duplicate_check(root: Path, paths: dict) -> dict:
    ledger = paths["idea_ledger"].read_text(encoding="utf-8")
    rows = [line for line in ledger.splitlines() if "A47" in line]
    if not rows:
        raise SystemExit("A47 preflight only: its declared ledger row is not yet visible; no Eye computation ran")
    research = json.loads(paths["research_map"].read_text(encoding="utf-8"))
    gaussian_nodes = [{k: n[k] for k in ("id", "title", "rule", "limits") if k in n}
                      for n in research.get("nodes", []) if "gaussian" in json.dumps(n).lower()]
    relevant = [{k: n[k] for k in ("id", "title", "rule", "limits") if k in n}
                for n in research.get("nodes", []) if n.get("id") == "mod101-mechanism-gap"]
    geometry_source = paths["S02_script_read_only"].read_text(encoding="utf-8")
    voxel_source = paths["rank_helper_definition_read_only"].read_text(encoding="utf-8")
    assert "DIGITS = [(0, 0), (0, 1), (1, 0), (0, -1), (-1, 0)]" in geometry_source
    assert "def upper_ranks" in voxel_source
    geometry_inputs = json.loads(paths["S02_inputs"].read_text(encoding="utf-8"))
    geometry_result = json.loads(paths["S02_result"].read_text(encoding="utf-8"))
    return {"ledger_rows": rows, "gaussian_map_nodes": gaussian_nodes,
            "ordinary_mod101_prior": relevant,
            "S02_scope": geometry_inputs["scope"],
            "S02_result": {"status": geometry_result["results"]["S02"]["status"],
                           "common_label_p": geometry_result["results"]["S02"]["label_permutation"]["menu_p"]},
            "distinction": "S02 geometric compactness/smoothness is not this checksum; ordinary mod101 sums have different label weights. The Gaussian quotient is still F101 under a fixed nonlinear recoding, not an independent modulus",
            "prior_limit": "Norm101 factorization and the reopened complex-number starter motivate this finite construction; sqrt joke is not an authored constraint or fixed101 prior. Historical all-nine sums and selections are known; no holdout claim"}


def menu(unique: list[dict], raw: list[dict]) -> list[dict]:
    output = []
    for frame, trim in FRAMES:
        for book in unique:
            raw_example = raw[book["raw_members"][0]]
            output.append({"id": len(output), "frame": frame, "trim_labels": trim,
                           "effective_book": book["id"], "raw_representative": raw_example["id"],
                           "raw_nominal_members": book["raw_members"]})
    return output


def evaluate(histograms: dict, cases: list[dict], unique: list[dict], mapping: list[int], retain: bool = False) -> dict:
    winner = None
    case_results = []
    for case in cases:
        book = unique[case["effective_book"]]["normalized_residue_book"]
        remainders = {name: sum(count * book[mapping[value]] for value, count in histogram.items()) % PRIME
                      for name, histogram in histograms[case["trim_labels"]].items()}
        count = sum(v == 0 for v in remainders.values())
        if winner is None or count > winner["closed_messages"]:
            winner = {"closed_messages": count, "candidate": case,
                      "normalized_remainders_mod101": remainders,
                      "closed_message_names": [name for name, value in remainders.items() if value == 0]}
        if retain:
            case_results.append({"candidate": case, "closed_messages": count, "normalized_remainders_mod101": remainders})
    if retain:
        winner["case_results"] = case_results
    return winner


def winner_gaussian_sums(messages: dict, candidate: dict, raw: list[dict]) -> dict:
    source = raw[candidate["raw_representative"]]
    sign = source["factor"][1]
    points = source["Gaussian_trigram_book"]
    output = {}
    for name, message in messages.items():
        values = message["values"][candidate["trim_labels"]:]
        z = (sum(points[v][0] for v in values), sum(points[v][1] for v in values))
        closed = divisible_direct(z, sign)
        item = {"labels": len(values), "Gaussian_sum_real_imag": z,
                "raw_projected_residue_mod101": residue(z, sign), "divisible_by_factor": closed}
        if closed:
            q = ((10 * z[0] + sign * z[1]) // PRIME, (10 * z[1] - sign * z[0]) // PRIME)
            assert mul(q, source["factor"]) == z
            item["exact_Gaussian_quotient"] = q
        output[name] = item
    return {"raw_representative": {k: source[k] for k in ("id", "base", "D4", "factor", "original_direction_digits")},
            "message_sums": output}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=ROOT_DEFAULT)
    args = parser.parse_args()
    started = time.perf_counter()
    work = Path(__file__).resolve().parents[1]
    root = args.root_inputs
    out = work / "results/tier1_gaussian_checksums_20261010"
    paths = {"messages": work / "data/derived/messages.json",
             "idea_ledger": root / "notes/IDEAS.md", "research_map": root / "data/research-map.json",
             "S02_script_read_only": root / "scripts/tier1_geometry.py",
             "S02_inputs": root / "results/tier1_geometry_20261010/INPUTS.json",
             "S02_result": root / "results/tier1_geometry_20261010/RESULT.json",
             "rank_helper_definition_read_only": root / "scripts/tier1_voxel.py"}
    duplicate = duplicate_check(root, paths)
    raw, unique, local_checks = books_and_checks()
    print("Gaussian division/quotient, D4/scalar and non-ordinary checksum checks passed", flush=True)
    messages = json.loads(paths["messages"].read_text(encoding="utf-8"))["messages"]
    assert len(messages) == 9
    for message in messages.values():
        assert all(isinstance(v, int) and 0 <= v < LABELS for v in message["values"])
        assert all(t["digits"] == [v // 25, (v // 5) % 5, v % 5]
                   for t, v in zip(message["trigrams"], message["values"]))
    histograms = {trim: {name: Counter(message["values"][trim:]) for name, message in messages.items()}
                  for _, trim in FRAMES}
    cases = menu(unique, raw)
    actual = evaluate(histograms, cases, unique, list(range(LABELS)), retain=True)
    rng = random.Random(SEED)
    null = []
    for trial in range(TRIALS):
        mapping = list(range(LABELS))
        rng.shuffle(mapping)
        row = evaluate(histograms, cases, unique, mapping)
        null.append({"trial": trial, **row})
    exceed = sum(row["closed_messages"] >= actual["closed_messages"] for row in null)
    p = (exceed + 1) / (TRIALS + 1)
    status = "SIGNAL" if p <= .01 else "NOTHING"
    numerical = (f"A47 {status}:192 nominal/24 effective cases; max closed{actual['closed_messages']}/9; "
                 f"{exceed}/{TRIALS} common-label menu null exceedances,p={p:.3f}; full/trim1/trim16, both10+-i factors.")
    print(numerical, flush=True)
    case_results = actual.pop("case_results")
    actual["literal_Gaussian_replay"] = winner_gaussian_sums(messages, actual["candidate"], raw)
    assert sum(v["divisible_by_factor"] for v in actual["literal_Gaussian_replay"]["message_sums"].values()) == actual["closed_messages"]
    result = {
        "idea": "A47", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "Source-fixed norm5 Gaussian trigrams have a norm101 sum checksum beyond known ordinary-label sums",
        "duplicate_check": duplicate,
        "algebra": {"canonical_trigram_digits": "For literal labelv0..82, (t0,t1,t2)=(v//25,(v//5)%5,v%5), matching the packet's canonical digit/coordinate ordering",
                    "Gaussian_digits": DIGITS, "formula": "z_beta(v)=d(t0)*beta^2+d(t1)*beta+d(t2); sum these complete trigram values over the selected message frame",
                    "bases": BASES, "D4": "Reflect all digit imaginary components or not, then multiply all digits by i^k for k0..3; centre0 fixed",
                    "factors": [[10, -1], [10, 1]],
                    "literal_divisibility": "(A+iB)/(10+s*i)=[(10A+sB)+i(10B-sA)]/101; both numerator components integral iffA-10sB=0mod101",
                    "scalar_deduplication": "Normalize each residue book by its nonzero residue atlabel1. Identical normalized books have exactly the same zero sums for every sequence and every common-label null; do not count D4 rotations as independent evidence",
                    "novel_statistic_scope": "Projected Gaussian sum is an F101 integer checksum under a nonlinear source-fixed label recoding. It is not a separate modulus and not an ordinary-label sum affine equivalent; explicitw0/w1/w2 witnesses cover the entire menu"},
        "menu": {"nominal": "4 bases x8 D4 digit assignments x2 factors x3 frames=192 settings",
                 "effective": "8 scalar-distinct codebooks x3 frames=24 distinct closure tests",
                 "frames": [{"name": frame, "trim_labels": trim} for frame, trim in FRAMES],
                 "metric": "One primary metric: maximum number of zero-sum/divisible complete messages among nine, across the entire declared menu",
                 "not_searched": "No whole-Gaussian-stream positional exponents, digit-order reversals, prefix-trie score, arbitrary offset/label fit, additional norm/modulus or perfect-closure requirement",
                 "body_lengths": {frame: {name: len(m["values"]) - trim for name, m in messages.items()} for frame, trim in FRAMES}},
        "observed": actual,
        "null": {"trials": TRIALS, "seed": SEED,
                 "rule": "One common uniform bijection pi of labels0..82 across all nine messages per trial; labelv acquires the fixed original canonical-trigram/Gaussian code of pi(v). No independent glyph permutations or extra digit range",
                 "preserves": "All equality/no-adjacent-repeat/shared-start structure, label support/frequency multiset, lengths, trim positions and message boundaries",
                 "implementation": "Use exact frame label histograms; lookup fixed book[pi(v)] before weighted sum. This is identical to literal common-label reconstruction and trigram encoding",
                 "menu": "All24 effective/192 nominal closure tests searched identically in actual and each null; one maximum, no independent-settings assumption",
                 "exceedances": exceed, "p_add_one_menu": p, "ties": "Conservative: ties count as exceedances",
                 "closed_max_distribution": dict(sorted(Counter(row["closed_messages"] for row in null).items())),
                 "minimum": min(row["closed_messages"] for row in null), "maximum": max(row["closed_messages"] for row in null),
                 "signal_rule": "Single whole-menu upper-tailp<=.01 over199 controls"},
        "implementation_checks": local_checks,
        "numerical_line": numerical,
        "limitations": [
            "Tier1 finite Gaussian codebook/checksum screen, not a Gaussian/arithmetic cipher-family exclusion, encoder, plaintext recovery or explanation of all nine messages",
            "Norm101 factorization follows elementary Gaussian arithmetic; neither it nor the sqrt joke proves an authored101 prior. Known ordinary-mod101 sums and historical selection results informed this exploratory direction",
            "All nine exposed messages are reused. No independent prediction/heldout validation, novel raw-mod101 observation or perfection requirement",
            "Single metric only, count of closed messages; no corpus/language score or all-prefix-trie evidence. The projected checksum measures one linear functional of the Gaussian recoding",
            "Within-screen common-label menu calibration does not correct the wider accumulated search and has empirical resolution1/200",
        ], "elapsed_seconds": time.perf_counter() - started,
    }
    save(out / "generated/CODEBOOKS.json", {"raw_nominal": raw, "effective": unique})
    save(out / "generated/CASE_RESULTS.json", case_results)
    save(out / "generated/NULL.json", {"seed": SEED, "rows": null})
    save(out / "RESULT.json", result)
    save(out / "INPUTS.json", {"idea": "A47", "inputs": {name: receipt(path) for name, path in paths.items()},
                              "owned_paths": [str(Path(__file__).resolve()), str(out)], "script": receipt(Path(__file__)),
                              "generated": {name: receipt(out / "generated" / name)
                                            for name in ("CODEBOOKS.json", "CASE_RESULTS.json", "NULL.json")},
                              "dependencies": "Python3 standard library only; named helper definitions read without import/execution",
                              "seed": SEED,
                              "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{root.resolve()}'"})
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}", flush=True)


if __name__ == "__main__":
    main()
