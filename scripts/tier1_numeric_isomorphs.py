#!/usr/bin/env python3
"""A44 Tier 1: exact numeric affine maps between repeat-bearing isomorphs.

Read only the named messages packet and root IDEA ledger/research map. No
plaintext inference or unknown-key recovery. All bulk events/nulls are written
under the owned ignored generated directory. Python standard library only.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import time


FIELD = 83
HEADER = 16
LENGTHS = (12, 16, 24)
TRIALS = 199
SEED = 202610100044
MIN_DISTINCT = 5
MIN_REPEATS = 2
MIN_CHANGED = 4
ROOT_DEFAULT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
INV = {x: pow(x, -1, FIELD) for x in range(1, FIELD)}


def file_receipt(path: Path) -> dict:
    b = path.read_bytes()
    return {"path": str(path.resolve()), "bytes": len(b),
            "sha256": hashlib.sha256(b).hexdigest()}


def save_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


def pattern_and_order(seq) -> tuple[tuple[int, ...], tuple[int, ...]]:
    seen = {}
    pattern = []
    order = []
    for x in seq:
        if x not in seen:
            seen[x] = len(order)
            order.append(x)
        pattern.append(seen[x])
    return tuple(pattern), tuple(order)


def undirected_map(pairs) -> tuple[tuple[int, int], ...]:
    """A bijection and its inverse are one tested correspondence event."""
    forward = tuple(sorted(pairs))
    inverse = tuple(sorted((y, x) for x, y in pairs))
    return min(forward, inverse)


def exact_affine(pairs) -> tuple[bool, int, int, int]:
    """Infer a,b from the first two distinct pairs; check EVERY other pair.

    The event map is an injective correspondence by exact equality-pattern
    construction. Repeated positions impose the same map, rather than acting
    as additional independent numeric equations.
    """
    (x0, y0), (x1, y1) = pairs[:2]
    delta_x = (x1 - x0) % FIELD
    assert delta_x and y0 != y1
    a = ((y1 - y0) * INV[delta_x]) % FIELD
    b = (y0 - a * x0) % FIELD
    assert a
    matched = sum((a * x + b) % FIELD == y for x, y in pairs)
    return matched == len(pairs), a, b, matched


def checks() -> dict:
    # Exhaust all nonzero affine scales/offsets on five source-fixed labels.
    xs = (0, 1, 17, 42, 82)
    for a in range(1, FIELD):
        for b in range(FIELD):
            pairs = tuple((x, (a * x + b) % FIELD) for x in xs)
            ok, aa, bb, matched = exact_affine(pairs)
            assert ok and (aa, bb, matched) == (a, b, len(xs))
            ok_inverse, *_ = exact_affine(tuple((y, x) for x, y in pairs))
            assert ok_inverse
    assert pattern_and_order((9, 4, 9, 8, 4))[0] == (0, 1, 0, 2, 1)
    assert pattern_and_order((2, 7, 2, 5, 7))[0] == (0, 1, 0, 2, 1)
    assert pattern_and_order((2, 7, 2, 5, 5))[0] != (0, 1, 0, 2, 1)
    pairs = tuple((x, (3 * x + 7) % FIELD) for x in xs)
    bad = pairs[:-1] + ((pairs[-1][0], (pairs[-1][1] + 1) % FIELD),)
    assert exact_affine(bad)[0] is False
    assert undirected_map(pairs) == undirected_map(tuple((y, x) for x, y in pairs))
    # A deterministic nonlinear permutation must retain the equality pattern
    # while removing this particular numerical affine example.
    perm = list(range(FIELD))
    perm[0], perm[2] = perm[2], perm[0]
    relabeled = tuple((perm[x], perm[y]) for x, y in pairs)
    assert exact_affine(relabeled)[0] is False
    source = (0, 1, 0, 17, 42, 82, 1)
    target = tuple((3 * x + 7) % FIELD for x in source)
    assert pattern_and_order(source)[0] == pattern_and_order(target)[0]
    assert pattern_and_order(tuple(perm[x] for x in source))[0] == pattern_and_order(source)[0]
    return {
        "affine_parameter_replay": "6806/6806 nonzero(a), b maps recovered exactly on five fixed labels; all inverses fit",
        "negative_example": "one changed third-or-later equation rejects the affine fit",
        "equality_patterns": "first-occurrence signatures agree exactly under injective label substitutions",
        "map_deduplication": "correspondence maps and their inverse use one canonical event",
        "nonlinear_relabel_example": "equality pattern retained; numerical affine example destroyed",
        "scope": "Local implementation checks only, not a held-out Eye test or recovery validation",
    }


def duplicate_check(ledger_path: Path, map_path: Path) -> dict:
    ledger = ledger_path.read_text(encoding="utf-8")
    rows = [line for line in ledger.splitlines() if "A44" in line]
    research = json.loads(map_path.read_text(encoding="utf-8"))
    nodes = research.get("nodes", [])
    known = {"affine-shuffle", "autonomous-recurrence", "third-order-feedback"}
    related = [{k: node[k] for k in ("id", "title", "rule", "limits") if k in node}
               for node in nodes if node.get("id") in known]
    possible = [{k: node[k] for k in ("id", "title", "rule") if k in node}
                for node in nodes
                if "numeric isomorph" in json.dumps(node).lower()
                or "equal-pattern windows" in json.dumps(node).lower()]
    return {"ledger_rows": rows, "exact_map_matches": possible,
            "historical_different_models": related,
            "scope": "Historical shuffle, autonomous recurrence and feedback tests do not test literal F83 maps between isomorphic windows"}


def enumerate_events(messages: dict) -> tuple[list[dict], dict]:
    events = {}
    counts = Counter()
    by_length = {}
    body_lengths = {}
    for name, message in messages.items():
        seq = message["values"]
        assert len(seq) >= HEADER + max(LENGTHS)
        assert all(isinstance(x, int) and 0 <= x < FIELD for x in seq)
        body_lengths[name] = len(seq) - HEADER
    for length in LENGTHS:
        groups = defaultdict(dict)
        c = Counter()
        for name, message in messages.items():
            body = tuple(message["values"][HEADER:])
            for reverse in (False, True):
                reading = body[::-1] if reverse else body
                for start in range(len(body) - length + 1):
                    seq = reading[start:start + length]
                    pattern, order = pattern_and_order(seq)
                    c["all_oriented_windows"] += 1
                    distinct = len(order)
                    repeats = length - distinct
                    if distinct < MIN_DISTINCT or repeats < MIN_REPEATS:
                        c["discarded_insufficient_distinct_or_repeats"] += 1
                        continue
                    c["repeat_bearing_windows"] += 1
                    first = HEADER + (len(body) - 1 - start if reverse else start)
                    ref = {"message": name, "reading": "reverse" if reverse else "forward",
                           "start_in_reading_after_header": start,
                           "first_full_value_index_zero_based": first,
                           "last_full_value_index_zero_based": first + (-1 if reverse else 1) * (length - 1),
                           "length": length}
                    bucket = groups[pattern]
                    if seq not in bucket:
                        bucket[seq] = {"order": order, "refs": []}
                    bucket[seq]["refs"].append(ref)
        c["equality_pattern_groups"] = len(groups)
        c["groups_with_multiple_window_occurrences"] = sum(sum(len(v["refs"]) for v in g.values()) >= 2 for g in groups.values())
        c["groups_with_nonidentical_sequences"] = sum(len(g) >= 2 for g in groups.values())
        for pattern, group in groups.items():
            values = list(group.values())
            for v in values:
                copies = len(v["refs"])
                c["discarded_equal_ciphertext_window_pairs"] += copies * (copies - 1) // 2
            for left, right in combinations(values, 2):
                pairs = tuple(zip(left["order"], right["order"]))
                assert len({x for x, _ in pairs}) == len({y for _, y in pairs}) == len(pairs)
                changed = sum(x != y for x, y in pairs)
                multiplicity = len(left["refs"]) * len(right["refs"])
                c["nonidentical_isomorph_window_pairs"] += multiplicity
                if changed < MIN_CHANGED:
                    c["discarded_fewer_than_four_changed_pairs"] += multiplicity
                    continue
                c["eligible_window_pair_occurrences"] += multiplicity
                key = undirected_map(pairs)
                if key not in events:
                    events[key] = {"pairs": key, "distinct_correspondences": len(key),
                                   "changed_distinct_pairs": changed,
                                   "lengths": set(), "repeat_constraints_range": [length - len(pairs)] * 2,
                                   "window_pair_occurrences": 0, "example_window_pairs": []}
                event = events[key]
                event["lengths"].add(length)
                repeats = length - len(pairs)
                event["repeat_constraints_range"][0] = min(event["repeat_constraints_range"][0], repeats)
                event["repeat_constraints_range"][1] = max(event["repeat_constraints_range"][1], repeats)
                event["window_pair_occurrences"] += multiplicity
                if len(event["example_window_pairs"]) < 4:
                    event["example_window_pairs"].append({"left": left["refs"][0], "right": right["refs"][0],
                                                          "canonical_map_may_be_inverse": tuple(sorted(pairs)) != key})
        by_length[str(length)] = dict(c)
        counts.update(c)
    output = []
    for key, event in sorted(events.items()):
        event["lengths"] = sorted(event["lengths"])
        event["id"] = len(output)
        output.append(event)
    coverage = {"body_lengths_after_header16": body_lengths,
                "by_length": by_length, "total": dict(counts),
                "distinct_correspondence_events": len(output),
                "event_distinct_counts": dict(sorted(Counter(e["distinct_correspondences"] for e in output).items())),
                "maximum_eligible_distinct_correspondences": max((e["distinct_correspondences"] for e in output), default=0),
                "deduplication": "One event per exact correspondence map or inverse, regardless of length, direction, position or repeated occurrences"}
    return output, coverage


def evaluate(events: list[dict], perm: list[int], retain: bool = False) -> dict:
    largest = 0
    count = 0
    occurrences = 0
    hits = []
    for event in events:
        pairs = tuple((perm[x], perm[y]) for x, y in event["pairs"])
        ok, a, b, matched = exact_affine(pairs)
        assert sum(x != y for x, y in pairs) == event["changed_distinct_pairs"]
        if not ok:
            continue
        assert (a, b) != (1, 0)
        count += 1
        largest = max(largest, len(pairs))
        occurrences += event["window_pair_occurrences"]
        if retain:
            hits.append({"event_id": event["id"], "a": a, "b": b,
                         "distinct_correspondences": len(pairs), "all_distinct_pairs_matched": matched,
                         "changed_distinct_pairs": event["changed_distinct_pairs"],
                         "lengths": event["lengths"], "repeat_constraints_range": event["repeat_constraints_range"],
                         "window_pair_occurrences": event["window_pair_occurrences"],
                         "example_window_pairs": event["example_window_pairs"]})
    result = {"statistic": [largest, count], "maximum_exact_fit_distinct_correspondences": largest,
              "exact_fit_distinct_events": count, "exact_fit_window_pair_occurrences": occurrences}
    if retain:
        result["exact_fit_examples"] = sorted(hits, key=lambda h: (-h["distinct_correspondences"], h["event_id"]))[:10]
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root-inputs", type=Path, default=ROOT_DEFAULT)
    args = parser.parse_args()
    started = time.perf_counter()
    work = Path(__file__).resolve().parents[1]
    out = work / "results/tier1_numeric_isomorphs_20261010"
    paths = {"messages": work / "data/derived/messages.json",
             "idea_ledger": args.root_inputs / "notes/IDEAS.md",
             "research_map": args.root_inputs / "data/research-map.json"}
    duplicate = duplicate_check(paths["idea_ledger"], paths["research_map"])
    local_checks = checks()
    print("local affine/pattern/inverse checks passed", flush=True)
    messages = json.loads(paths["messages"].read_text(encoding="utf-8"))["messages"]
    events, coverage = enumerate_events(messages)
    actual = evaluate(events, list(range(FIELD)), retain=True)
    rng = random.Random(SEED)
    null_rows = []
    for trial in range(TRIALS):
        perm = list(range(FIELD))
        rng.shuffle(perm)
        row = evaluate(events, perm)
        row["trial"] = trial
        null_rows.append(row)
    stat = tuple(actual["statistic"])
    exceed = sum(tuple(row["statistic"]) >= stat for row in null_rows)
    p = (exceed + 1) / (TRIALS + 1)
    status = "SIGNAL" if p <= .01 and actual["exact_fit_distinct_events"] else "NOTHING"
    numeric = (f"A44 {status}: {len(events)} distinct eligible maps from "
               f"{coverage['total'].get('eligible_window_pair_occurrences', 0)} window pairs; "
               f"exact fits={actual['exact_fit_distinct_events']}, max distinct={actual['maximum_exact_fit_distinct_correspondences']}; "
               f"{exceed}/{TRIALS} common-label menu null exceedances, p={p:.3f}; header16, lengths12/16/24.")
    print(numeric, flush=True)
    result = {
        "idea": "A44", "tier": 1, "date": "2026-10-10", "status": status,
        "hypothesis": "Nonidentity equality-pattern passages have exact affine substitutions over the literal numerical labels F83",
        "duplicate_check": duplicate,
        "definition": {
            "field": "F83, literal canonical values0..82, zero retained",
            "header_labels_trimmed": HEADER, "window_lengths": list(LENGTHS),
            "directions": "Both forward and reverse canonical readings; every start within each of nine body streams, no crossing message boundaries",
            "pattern": "First-occurrence integer equality signature; two windows share a signature iff a bijective symbol correspondence exists",
            "eligibility": "At least5 distinct correspondences, length-distinct>=2 repeat constraints, and at least4 changed distinct pairs",
            "identity_copies": "Identical ciphertext windows discarded; identity maps therefore excluded",
            "repeat_constraints": "Repeated positions are necessary pattern checks, not independent affine equations",
            "map_deduplication": "Exact pair-set maps deduplicated across all window occurrences, lengths and both directions; a map and its inverse count once",
            "affine_fit": "First two distinct source/target pairs uniquely determine a!=0,b mod83; EVERY distinct correspondence, including all remaining pairs, is checked exactly",
            "primary_statistic": "Lexicographic (largest distinct-correspondence count among exact eligible fits, total distinct eligible exact-fit maps); (0,0) when no exact fit",
            "menu_correction": "One statistic on the union of every searched length, direction, start, message and eligible pair; same union in each null",
            "signal_rule": "At least one exact eligible fit and add-one whole-menu upper tail<=.01 over199 nulls; no partial-fit metric, text score or tuned diagnostic",
        },
        "coverage": coverage, "observed": actual,
        "null": {
            "type": "199 common83-label permutations, one bijection shared by all nine messages per trial",
            "seed": SEED, "trials": TRIALS,
            "preserves": "Every equality pattern/isomorph occurrence, eligible pair, distinct/repeat/changed counts, event/inverse deduplication, window lengths/positions and header trimming",
            "efficient_replay": "Candidate correspondence events computed once; each trial conjugates every pair by its common permutation. This is exactly equivalent to regrouping relabeled windows because all eligibility and map-equality relations are invariant",
            "exceedances": exceed, "add_one_menu_p": p, "ties": "Ties count as exceedances",
            "null_exact_fit_counts": dict(sorted(Counter(row["exact_fit_distinct_events"] for row in null_rows).items())),
            "null_maximum_distinct_strengths": dict(sorted(Counter(row["maximum_exact_fit_distinct_correspondences"] for row in null_rows).items())),
            "minimum_statistic": list(min(tuple(row["statistic"]) for row in null_rows)),
            "maximum_statistic": list(max(tuple(row["statistic"]) for row in null_rows)),
        },
        "implementation_checks": local_checks, "numerical_line": numeric,
        "limitations": [
            "Tier1 finite window screen, not an exclusion of affine or other cipher families, unknown-key recovery, plaintext recovery or biological/source interpretation",
            "Equal ciphertext patterns do not establish equal plaintext passages. Numerical affine support alone would require a concrete new encoder and Tier2 validation",
            "All nine known messages are reused; no fresh held-out validation. Overlaps/repeated copies are dependent and neither window nor map counts are treated as independent trials",
            "Only exact full correspondence fits in literal F83 are tested; no partial fits, relabeling search, alternative moduli, larger windows or flexible alignments",
            "Within-screen menu null has resolution1/200; wider accumulated search-program selection is not corrected",
        ],
        "elapsed_seconds": time.perf_counter() - started,
    }
    save_json(out / "generated/CANDIDATE_EVENTS.json", {"events": events})
    save_json(out / "generated/NULL.json", {"seed": SEED, "rows": null_rows})
    save_json(out / "RESULT.json", result)
    inputs = {"idea": "A44", "inputs": {name: file_receipt(path) for name, path in paths.items()},
              "owned_paths": [str(Path(__file__).resolve()), str(out)],
              "script": file_receipt(Path(__file__)),
              "generated": {name: file_receipt(out / "generated" / name)
                            for name in ("CANDIDATE_EVENTS.json", "NULL.json")},
              "dependencies": "Python3 standard library only", "seed": SEED,
              "regeneration_command_powershell": f"python '{Path(__file__).resolve()}' --root-inputs '{args.root_inputs.resolve()}'"}
    save_json(out / "INPUTS.json", inputs)
    print(f"elapsed_seconds={result['elapsed_seconds']:.3f}", flush=True)


if __name__ == "__main__":
    main()
