#!/usr/bin/env python3
"""A54 Tier1: exact cyclic-BWT last-column validity under literal label order.

No sentinel, row-index language selection, corpus, alphabet-order fit or
recovery. Exact named packet/ledger/map only; Python standard library.
"""

from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import time


ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
TRIALS = 999
SEED = 202610100054
HEADER = 16
MENU = (
    {"id": 0, "frame": "full_canonical_message", "trim": 0, "reverse_last_column": False},
    {"id": 1, "frame": "full_canonical_message", "trim": 0, "reverse_last_column": True},
    {"id": 2, "frame": "header16_body", "trim": 16, "reverse_last_column": False},
    {"id": 3, "frame": "header16_body", "trim": 16, "reverse_last_column": True},
)


def receipt(path: Path) -> dict:
    raw = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def canonical_rotation(word: bytes) -> bytes:
    return min(word[i:] + word[:i] for i in range(len(word)))


@lru_cache(maxsize=4096)
def cyclic_bwt(word: bytes) -> bytes:
    """Literal sorted-rotation transform, with no sentinel or primary index."""
    assert word
    rotations = sorted(word[i:] + word[:i] for i in range(len(word)))
    return bytes(rotation[-1] for rotation in rotations)


def stable_lf(last: bytes) -> tuple[int, ...]:
    counts = Counter(last)
    starts = {}
    total = 0
    for symbol in sorted(counts):
        starts[symbol] = total
        total += counts[symbol]
    seen = Counter()
    result = []
    for symbol in last:
        result.append(starts[symbol] + seen[symbol])
        seen[symbol] += 1
    assert sorted(result) == list(range(len(last)))
    return tuple(result)


def lf_cycles(lf: tuple[int, ...]) -> list[tuple[int, ...]]:
    visited = set()
    cycles = []
    for start in range(len(lf)):
        if start in visited:
            continue
        component = []
        row = start
        while row not in visited:
            visited.add(row)
            component.append(row)
            row = lf[row]
        assert row == start
        cycles.append(tuple(component))
    assert len(visited) == len(lf)
    return cycles


def check_column(last: bytes, retain: bool = False) -> dict:
    assert last
    n = len(last)
    lf = stable_lf(last)
    components = lf_cycles(lf)
    matches = []
    candidates = []
    for cycle in components:
        # The first row is the smallest row in this LF component. D3 reads
        # predecessor symbols backwards; repeat the LF traversal until exactly
        # n symbols have been obtained, even in periodic or invalid inputs.
        backward = bytes(last[row] for row in cycle)
        full = bytes(backward[i % len(backward)] for i in range(n))[::-1]
        full = canonical_rotation(full)
        regenerated = cyclic_bwt(full)
        same_histogram = Counter(full) == Counter(last)
        exact = regenerated == last and same_histogram and len(full) == n
        matches.append(exact)
        if retain:
            candidates.append({"LF_component_rows": cycle, "cycle_length": len(cycle),
                               "canonical_cycle_word": list(canonical_rotation(backward[::-1])),
                               "full_candidate_length": len(full), "full_frame_histogram_matches": same_histogram,
                               "candidate_sha256": hashlib.sha256(full).hexdigest(),
                               "exact_reencode": exact,
                               "regenerated_mismatch_count": sum(a != b for a, b in zip(regenerated, last)),
                               "first8_mismatch_positions": [i for i, (a, b) in enumerate(zip(regenerated, last)) if a != b][:8],
                               "canonical_full_candidate_labels": list(full)})
    valid = any(matches)
    # No false rejection of genuine periodic sources: each component must
    # independently reproduce the same full-length cyclic source up to rotation.
    if valid:
        assert all(matches)
        assert len({len(c) for c in components}) == 1
        assert len(components) * len(components[0]) == n
    result = {"length": n, "exact_valid": valid, "LF_cycle_count": len(components),
              "LF_cycle_lengths": sorted(len(c) for c in components),
              "whole_frame_rows_covered": sum(len(c) for c in components),
              "full_length_candidates_checked": len(components),
              "exact_matching_components": sum(matches),
              "valid_type": "single_cycle" if valid and len(components) == 1 else "periodic_multicycle" if valid else "invalid",
              "periodic_repetitions": len(components) if valid else None}
    if retain:
        result["stable_LF_permutation"] = lf
        result["components"] = candidates
    return result


def fixtures() -> dict:
    source_count = column_count = periodic_sources = 0
    by_length = {}
    for n in range(1, 7):
        words = [bytes(t) for t in product(range(3), repeat=n)]
        images = {cyclic_bwt(word) for word in words}
        valid_columns = invalid_columns = 0
        for word in words:
            last = cyclic_bwt(word)
            replay = check_column(last, retain=True)
            assert replay["exact_valid"]
            expected = canonical_rotation(word)
            assert all(bytes(c["canonical_full_candidate_labels"]) == expected for c in replay["components"])
            source_count += 1
            periodic_sources += replay["valid_type"] == "periodic_multicycle"
        # Independent brute-force source image set also checks every invalid
        # possible last column, not just encode/decode positive cases.
        for last in words:
            valid = check_column(last)["exact_valid"]
            assert valid == (last in images)
            column_count += 1
            valid_columns += valid
            invalid_columns += not valid
        by_length[str(n)] = {"source_words": len(words), "distinct_valid_last_columns": valid_columns,
                             "invalid_last_columns": invalid_columns}
    negative = check_column(bytes((0, 1)), retain=True)
    assert negative["exact_valid"] is False and negative["LF_cycle_lengths"] == [1, 1]
    assert [c["canonical_cycle_word"] for c in negative["components"]] == [[0], [1]]
    periodic = check_column(cyclic_bwt(bytes((0, 1)) * 3), retain=True)
    assert periodic["exact_valid"] and periodic["LF_cycle_lengths"] == [2, 2, 2]
    # Order dependence is an explicit counterexample to null invariance.
    before, after = bytes((0, 1, 2)), bytes((1, 2, 0))
    assert not check_column(before)["exact_valid"] and check_column(after)["exact_valid"]
    return {"positive_source_roundtrips": f"{source_count}/1092 exact three-symbol source words through length6",
            "complete_tiny_column_oracle": f"{column_count}/1092 possible last columns agree with exhaustive source-image membership",
            "periodic_source_words_retained": periodic_sources,
            "by_length": by_length,
            "distinct_cycle_invalid_fixture": {"last_column": [0, 1], "cycle_lengths": [1, 1], "cycle_words": [[0], [1]], "valid": False},
            "periodic_fixture": {"source": [0, 1, 0, 1, 0, 1], "last_column": list(cyclic_bwt(bytes((0, 1)) * 3)),
                                 "cycle_lengths": [2, 2, 2], "valid": True},
            "relabeling_invariance": {"invariant": False,
                                      "example": "L[0,1,2] invalid; common substitution0->1,1->2,2->0 yields L[1,2,0] valid under numeric order"},
            "scope": "Local exhaustive implementation tests before Eye evaluation; no independent Eye prediction, plaintext or row-index recovery"}


def evaluate(messages: dict, relabel: list[int], retain: bool = False) -> dict:
    cases = []
    best = None
    bulk = []
    for candidate in MENU:
        details = {}
        for name, message in messages.items():
            last = bytes(relabel[value] for value in message["values"][candidate["trim"]:])
            if candidate["reverse_last_column"]:
                last = last[::-1]
            checked = check_column(last, retain=retain)
            if retain:
                bulk.append({"candidate_id": candidate["id"], "message": name, "last_column_labels": list(last), **checked})
                checked = {k: v for k, v in checked.items() if k not in ("stable_LF_permutation", "components")}
            details[name] = checked
        count = sum(row["exact_valid"] for row in details.values())
        case = {"candidate": candidate, "valid_messages": count,
                "valid_message_names": [name for name, row in details.items() if row["exact_valid"]],
                "single_cycle_valid_messages": sum(row["valid_type"] == "single_cycle" for row in details.values()),
                "periodic_multicycle_valid_messages": sum(row["valid_type"] == "periodic_multicycle" for row in details.values())}
        if retain:
            case["per_message"] = details
        cases.append(case)
        if best is None or count > best["valid_messages"]:
            best = case
    result = {"menu_max_valid_messages": best["valid_messages"], "winning_candidate": best["candidate"],
              "winning_valid_message_names": best["valid_message_names"]}
    if retain:
        result["cases"] = cases
        result["bulk"] = bulk
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=ROOT_DEFAULT)
    args = parser.parse_args()
    started = time.perf_counter()
    work = Path(__file__).resolve().parents[1]
    out = work / "results/tier1_bwt_20261010"
    paths = {"messages": work / "data/derived/messages.json",
             "idea_ledger": args.root_inputs / "notes/IDEAS.md", "research_map": args.root_inputs / "data/research-map.json"}
    ledger = paths["idea_ledger"].read_text(encoding="utf-8")
    research = json.loads(paths["research_map"].read_text(encoding="utf-8"))
    rows = [line for line in ledger.splitlines() if "A54" in line]
    assert rows, "A54 must be declared in the root ledger first"
    duplicate = {"ledger_rows": rows,
                 "map_matches": [{k: n[k] for k in ("id", "title", "rule", "limits") if k in n}
                                 for n in research.get("nodes", [])
                                 if any(t in json.dumps(n).lower() for t in ("burrows", "wheeler", "lf-cycle", "cyclic-bwt"))],
                 "scope": "Exact numeric-order cyclic-BWT structural validity, no plaintext/alphabet-order fit"}
    local_checks = fixtures()
    print("1092 source roundtrips +1092 complete last-column oracle cases passed; periodic/invariance fixtures passed", flush=True)
    messages = json.loads(paths["messages"].read_text(encoding="utf-8"))["messages"]
    assert len(messages) == 9
    assert all(all(isinstance(value, int) and 0 <= value < 83 for value in message["values"]) for message in messages.values())
    actual = evaluate(messages, list(range(83)), retain=True)
    rng = random.Random(SEED)
    null = []
    for trial in range(TRIALS):
        relabel = list(range(83))
        rng.shuffle(relabel)
        null.append({"trial": trial, **evaluate(messages, relabel)})
        if (trial + 1) % 100 == 0:
            print(f"null {trial + 1}/{TRIALS}", flush=True)
    exceed = sum(row["menu_max_valid_messages"] >= actual["menu_max_valid_messages"] for row in null)
    p = (exceed + 1) / (TRIALS + 1)
    status = "SIGNAL" if p <= .01 else "NOTHING"
    numeric = (f"A54 {status}:4 literal-order cyclic-BWT settings, max valid{actual['menu_max_valid_messages']}/9; "
               f"{exceed}/{TRIALS} common-label menu null exceedances,p={p:.3f}; "
               f"periodic multi-cycle inputs retained, no sentinel/index/language fit.")
    print(numeric, flush=True)
    bulk = actual.pop("bulk")
    result = {
        "idea": "A54", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "Literal numeric labels are a cyclic Burrows-Wheeler last column under their numeric order",
        "duplicate_check": duplicate,
        "primary_source": {"authors": "M. Burrows and D.J. Wheeler", "title": "A Block-sorting Lossless Data Compression Algorithm",
                           "report": "Digital SRC Research Report124", "date": "1994-05-10",
                           "url": "https://www.cl.cam.ac.uk/teaching/0102/DSAlgs/SRC-124.pdf", "accessed": "2026-10-10",
                           "page_claims": ["Printed p2 (PDF page8): AlgorithmC sorts cyclic rotations and emits last columnL plus original-row indexI",
                                           "Printed pp3–4 (PDF pages9–10): AlgorithmD stably matches kth occurrences and reconstructs predecessors backwards",
                                           "Printed p5 (PDF page11): periodic source strings can revisit an inverse component instead of visiting every row once"],
                           "scope": "Original mathematical transform/inverse text only; no paper software or downloaded code execution"},
        "definition": {"ordered_alphabet": "Literal0..82 numeric ascending order, zero is ordinary data",
                       "LF": "LF[j]=count(Lsymbols<L[j])+count(L[k]=L[j] for k<j), stable occurrence matching",
                       "cycles": "Enumerate the complete LF permutation. Each component starts at its smallest row index; all rows are accounted for",
                       "inverse_candidate": "From each component, read predecessor labels through exactlyN LF steps, reverse to form a completeN-label candidate, then take its lexicographically minimum rotation",
                       "canonicalization": "Rotation removes arbitrary row-index orientation only; no language, codebook, key, primary-row score or alphabet-order optimization",
                       "validity": "Regenerate the literal sorted cyclic-rotation last column and require exact equality with allN original labels and identical full label histogram. A partial component alone is never accepted",
                       "periodic": "Genuine periodic multi-cycle sources are accepted: every component repeats the same primitive cyclic word and independently reconstructs/re-encodes the same full frame",
                       "criterion": "At least one exact full-frame candidate from an LF component; implementation additionally checks that genuine fits agree from all components",
                       "no_sentinel": "No new symbol appended or sentinel occurrence invented; absent row index means validity is only up to source rotation"},
        "menu": {"count": 4, "settings": MENU,
                 "statistic": "One primary maximum count of exact-valid messages among nine, over all4 shared framing/direction settings",
                 "not_tested": "No language criterion, adaptive primary-row index, sorting-permutation recovery, move-to-front or post-BWT coding stages"},
        "observed": actual,
        "null": {"trials": TRIALS, "seed": SEED,
                 "rule": "One common uniform0..82 label bijection per trial, applied to all nine canonical streams before trimming/reversing/LF; no independent glyph randomization",
                 "preserves": "Every equality/shared-start/adjacent-inequality pattern, label support/multiplicity, message length, frame and direction",
                 "order_dependence": "Numeric-order LF validity is not invariant to arbitrary label substitution; explicit tiny fixture verifies this",
                 "menu": "The same4-setting maximum is computed for observed and every null; no independent-settings assumption",
                 "exceedances": exceed, "p_add_one_menu": p, "ties": "Conservative ties count as exceedances",
                 "menu_max_distribution": dict(sorted(Counter(row["menu_max_valid_messages"] for row in null).items())),
                 "null_min": min(row["menu_max_valid_messages"] for row in null), "null_max": max(row["menu_max_valid_messages"] for row in null),
                 "signal_rule": "Whole-menu upper-tailp<=.01; valid last-column grammar alone is not a plaintext claim"},
        "implementation_checks": local_checks, "numerical_line": numeric,
        "limitations": [
            "Tier1 literal-order cyclic-BWT capacity/structure screen only, not a BWT/compression-family exclusion or plaintext/key recovery",
            "No authored numeric sorting order, row index or content interpretation established. All-nine packet is reused/exposed; no heldout validation",
            "Periodic sources explicitly retained; failed multicycle full re-encode tests apply only to this finite literal-order framing menu",
            "Other alphabet orders, omitted index/framing rules, sentinel formats, move-to-front, encryption or subsequent coding remain untested; no fitted rescue",
            "Within-screen999-control menu tail has resolution1/1000 and does not correct the broader accumulated idea search",
        ], "elapsed_seconds": time.perf_counter() - started,
    }
    save(out / "generated/ACTUAL_COMPONENTS.json", bulk)
    save(out / "generated/NULL.json", {"seed": SEED, "rows": null})
    save(out / "RESULT.json", result)
    save(out / "INPUTS.json", {"idea": "A54", "inputs": {name: receipt(path) for name, path in paths.items()},
                              "owned_paths": [str(Path(__file__).resolve()), str(out)], "script": receipt(Path(__file__)),
                              "generated": {name: receipt(out / "generated" / name) for name in ("ACTUAL_COMPONENTS.json", "NULL.json")},
                              "dependencies": "Python3 standard library only; original paper viewed as text, no external source execution",
                              "seed": SEED,
                              "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{args.root_inputs.resolve()}'"})
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}", flush=True)


if __name__ == "__main__":
    main()
