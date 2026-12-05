"""Certify fixed affine-source cribs without assigning an Eye wheel chart."""

import argparse
import json
import random
from collections import Counter
from itertools import accumulate, combinations, product
from pathlib import Path
from time import perf_counter

import wheel
from chart_certificate import (Audit, PrefixVerifier, RowSpace, equality, forbidden_index,
                               panel_ceiling, signature)
from replay import OUT, P, PANELS, STARTS, physical_bodies, rebuilt_menu


MODE = "affine_arbitrary_chart"


def interval_directions(wire, ranks, prime):
    assert len(wire) == len(ranks) + 1 and len(ranks) < prime
    partial = tuple(accumulate(ranks, initial=0))
    required = set()
    forbidden = set()
    for i, j in combinations(range(len(wire)), 2):
        average = (partial[j] - partial[i]) * pow(j - i, -1, prime) % prime
        if wire[i] == wire[j]:
            required.add(average)
        else:
            forbidden.add(average)
    if len(required) > 1:
        return "incompatible_repeats", 0
    if required & forbidden:
        return "glyph_collision", 0
    if len(forbidden) == prime:
        return "all_directions_forbidden", 0
    if required:
        return "compatible", 1
    return "compatible", prime - len(forbidden)


def affine_local(previous, current, rank, prime):
    assert previous != current
    row = {current: 1, previous: -1, prime + 1: -1}
    if rank:
        row[prime] = -rank
    return row


def affine_prefixes(wire, ranks, prime):
    rows = []
    intervals = accumulate(ranks)
    for t, (current, rank_sum) in enumerate(zip(wire[1:], intervals), 1):
        row = {prime + 1: -t}
        if rank_sum % prime:
            row[prime] = -rank_sum
        if current != wire[0]:
            row.update(equality(current, wire[0]))
        rows.append(row)
    return rows


def independent_e1(wire, ranks, prime):
    space = RowSpace(affine_prefixes(wire, ranks, prime), prime)
    multiplier = signature(space.project(equality(prime)), prime)
    if not multiplier:
        return "incompatible_repeats", 0
    forbidden = {multiplier}
    for u, v in combinations(sorted(set(wire)), 2):
        projected = signature(space.project(equality(u, v)), prime)
        if not projected:
            return "glyph_collision", 0
        forbidden.add(projected)
    if len(set(wire)) < len(wire):
        return "compatible", 1
    count = prime + 1 - len(forbidden)
    return ("compatible", count) if count else ("all_directions_forbidden", 0)


def e1_slice(body, start, length):
    return body[start - 1:start + length]


def test_placement(bodies, ranks, start, aliases, audit):
    wire = e1_slice(bodies["east1"], start, len(ranks))
    status, count = interval_directions(wire, ranks, P)
    assert (status, count) == independent_e1(wire, ranks, P)
    result = {"e1": status, "direction_count": count, "transfer_unresolved": False}
    verifier = PrefixVerifier(affine_prefixes(wire, ranks, P), P)
    if status == "incompatible_repeats":
        audit.verify((MODE, aliases, start, "east1"), verifier, ("zero_multiplier", equality(P)), [], [])
    elif status == "glyph_collision":
        for u, v in combinations(sorted(set(wire)), 2):
            row = equality(u, v)
            if not verifier.resolve(row)[0]:
                audit.verify((MODE, aliases, start, "east1"), verifier, ("glyph_collision", row), [], [])
                break
        else:
            raise AssertionError("the collision has no independent witness")
    if not count:
        return result

    equations = {panel: [affine_local(bodies[panel][start + i - 1], bodies[panel][start + i], rank, P)
                         for i, rank in enumerate(ranks)] for panel in PANELS}
    labels = sorted({v for panel in PANELS for v in e1_slice(bodies[panel], start, len(ranks))})
    space = RowSpace(equations["east1"], P)
    assert len(verifier.pivots) == len(space.pivots)
    relations = [("glyph_collision", equality(u, v)) for u, v in combinations(labels, 2)]
    relations.append(("zero_multiplier", equality(P)))
    forbidden = forbidden_index(space, relations)
    assert () not in forbidden
    ceilings = {}
    for panel in PANELS[1:]:
        projected = [signature(space.project(eq), P) for eq in equations[panel]]
        ceilings[panel] = panel_ceiling(projected, equations[panel], forbidden, (MODE, aliases, start, panel),
                                        verifier, audit, threshold=12)
    result["panels"] = ceilings
    result["transfer_unresolved"] = sum(v["ceiling"] >= 12 for v in ceilings.values()) >= 2
    return result


def toy_audit():
    rows = Counter()
    for prime in (3, 5):
        for length in range(1, min(4, prime - 1) + 1):
            for tail in product(range(prime), repeat=length):
                wire = (0, *tail)
                if any(u == v for u, v in zip(wire, tail)):
                    continue
                for ranks in product(range(prime), repeat=length):
                    status, directions = interval_directions(wire, ranks, prime)
                    assert (status, directions) == independent_e1(wire, ranks, prime)
                    compatible = 0
                    for a, b in product(range(1, prime), range(prime)):
                        chart_values = [value % prime for value in accumulate((a * rank + b for rank in ranks), initial=0)]
                        edges = set(zip(wire, chart_values))
                        count = len(set(wire))
                        compatible += len(edges) == len(set(chart_values)) == count
                    assert compatible == directions * (prime - 1), (prime, wire, ranks)
                    rows[f"F{prime}/{status}"] += 1
    return rows


def supplied_controls():
    sources, by_source, _ = wheel.source_menu()
    rng = random.Random(4201204)
    audit = Audit()
    rows = []
    for case, trial, positive, decoy in wheel.control_packets(sources, by_source):
        reordering = [v for v in range(P) if v != 66]
        rng.shuffle(reordering)
        reordering.insert(66, 66)
        mapped = [{panel: [reordering[v] for v in wire] for panel, wire in packet.items()}
                  for packet in (positive, decoy)]
        outcomes = [test_placement(bodies, trial.ranks, case["start"], [trial.crib], audit) for bodies in mapped]
        assert all(r["e1"] == "compatible" for r in outcomes)
        assert outcomes[0]["transfer_unresolved"], (case, outcomes[0])
        rows.append({**case, "positives_survive": True, "decoy_survives": outcomes[1]["transfer_unresolved"]})
    assert len(rows) == 24
    return {"rows": rows, "positives_survive": len(rows), "decoys_survive": sum(row["decoy_survives"] for row in rows),
            "verified_certificates": audit.counts}


def run_controls():
    start = perf_counter()
    return {"tiny": toy_audit(), "supplied": supplied_controls(), "script_sha256": wheel.sha256(Path(__file__)),
            "seconds": perf_counter() - start}


def run_eye():
    start = perf_counter()
    controls = wheel.load_json(OUT / "affine_chart_controls.json")
    assert controls["script_sha256"] == wheel.sha256(Path(__file__))
    assert controls["supplied"]["positives_survive"] == 24
    bodies, _ = physical_bodies()
    _, _, groups = wheel.source_menu()
    _, rebuilt_groups = rebuilt_menu()
    assert {frozenset((t.crib, t.alphabet) for t in group) for group in groups} == {
        frozenset(group) for group in rebuilt_groups.values()}
    audit = Audit()
    by_start = {s: Counter() for s in STARTS}
    rows = []
    for group_index, group in enumerate(groups):
        ranks = group[0].ranks
        aliases = sorted({t.crib for t in group})
        for place in STARTS:
            decision = test_placement(bodies, ranks, place, aliases, audit)
            if decision["e1"] != "compatible":
                label = decision["e1"]
            elif decision["transfer_unresolved"]:
                label = "unresolved"
            else:
                label = "transfer_rejected"
            by_start[place][label] += 1
            rows.append({"class": group_index, "start": place, **decision})
    return {"rows": rows, "by_start": by_start, "verified_certificates": audit.counts,
            "witness_examples": audit.examples, "seconds": perf_counter() - start}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    if args.stage == "controls":
        result = run_controls()
        wheel.save_json(OUT / "affine_chart_controls.json", result)
        print(json.dumps({"tiny": result["tiny"], "positive_survival": result["supplied"]["positives_survive"],
                          "decoy_survival": result["supplied"]["decoys_survive"], "seconds": result["seconds"]}))
    else:
        result = run_eye()
        wheel.save_json(OUT / "affine_chart_eye.json", result)
        print(json.dumps({key: value for key, value in result.items() if key not in ("rows", "witness_examples")}))


if __name__ == "__main__":
    main()
