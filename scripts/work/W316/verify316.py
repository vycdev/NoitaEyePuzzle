"""Independently verify physical witnesses, proofs, and the sealed paired cohort."""

import argparse
from collections import Counter, defaultdict, deque
from itertools import pairwise, product
from random import Random
import tempfile
from time import perf_counter, process_time

from packets316 import (
    ANCHOR, ANSWERS, CHOICES, COMMIT, DOC_FREEZE, GEN, LABELS, METHODS, PHASES, RESULTS,
    ROOT, TICKETS, TRIM, digest, draw, dump, inputs, nominal, prior, read, utc, valid,
)
from cut_controls import interval_options
from full_links import assemble_links
from models import projection
from proof_audit import root_unit_conflict
from run316 import PAIRS, PACKET_CAP, choose_candidates
from split_reset import formula_hash
from pysat.solvers import Minisat22


def streaming_tapes(bodies, choices=CHOICES, trim=TRIM):
    frames = []
    for cells, phases in zip(bodies, choices, strict=True):
        buckets = {phase: [] for phase in phases}
        for phase in phases:
            triple = []
            for index, cell in enumerate(cells):
                if index >= trim + phase:
                    triple.append(cell)
                    if len(triple) == 3:
                        buckets[phase].append(triple)
                        triple = []
        frames.append(tuple(buckets.items()))
    return frames


def path(profiles, classes):
    """Solve all prefix bounds, keeping exact one-hot entering states."""
    level = [0] * classes
    offsets = [tuple(level)]
    for counts in profiles:
        level = [total + 1 - count for total, count in zip(level, counts, strict=True)]
        offsets.append(tuple(level))
    low = tuple(map(min, zip(*offsets, strict=True)))
    high = tuple(map(max, zip(*offsets, strict=True)))
    entries = ((0,), (1,)) if classes == 1 else tuple(
        tuple(int(c == state) for c in PHASES) for state in PHASES)
    for entry in entries:
        if all(a <= b and b <= c for a, b, c in zip(
                (-value for value in low), entry, (1 - value for value in high), strict=True)):
            return [tuple(a + b for a, b in zip(entry, step, strict=True)) for step in offsets]
    return None


def profiles_for(tape, chart, classes):
    counts = [Counter(chart[glyph] for glyph in triple) for triple in tape]
    return [tuple(row[c] for c in range(classes)) for row in counts]


def prefix_cuts(profiles, classes):
    combined = [None] if path(profiles, classes) is not None else []
    combined.extend(cut for cut in range(1, len(profiles))
                    if path(profiles[:cut], classes) is not None and
                    path(profiles[cut:], classes) is not None)
    return combined


def replay_full(tapes, witness, labels=LABELS, anchor=ANCHOR):
    chart = dict(witness["chart"])
    if len(witness["chart"]) != len(labels) or set(chart) != set(labels) or set(chart.values()) != set(PHASES):
        raise ValueError("the chart does not partition exactly the registered inventory")
    if chart[anchor] != 0:
        raise ValueError("the full witness changed the anchor")
    panels, emitted = [], 0
    for panel, phase, cut in zip(tapes, witness["phases"], witness["cuts"], strict=True):
        if phase not in dict(panel):
            raise ValueError("the witness phase is outside the physical menu")
        tape = dict(panel)[phase]
        profiles = profiles_for(tape, chart, 3)
        cuts = prefix_cuts(profiles, 3)
        if cuts != list(interval_options(profiles, 3)) or cut not in cuts:
            raise ValueError("the physical reset disagrees with independently enumerated prefix bounds")
        runs = [(tape, profiles)] if cut is None else [
            (tape[:cut], profiles[:cut]), (tape[cut:], profiles[cut:])]
        for triples, words in runs:
            states = path(words, 3)
            for original, (left, right) in zip(triples, pairwise(states), strict=True):
                counts = [1 + a - b for a, b in zip(left, right, strict=True)]
                pools = [deque(glyph for glyph in original if chart[glyph] == c) for c in PHASES]
                if counts != list(map(len, pools)):
                    raise ValueError("emission inventory disagrees with the one-hot link")
                emitted_triple = [pools[chart[glyph]].popleft() for glyph in original]
                if emitted_triple != original or any(pools):
                    raise ValueError("the witness did not reproduce the ordered triplet")
                emitted += len(emitted_triple)
        physical = [b for b in cuts if b is not None]
        panels.append({"phase": phase, "cut": cut, "continuous": None in cuts,
                       "interval": [physical[0], physical[-1]] if physical else None,
                       "triplets": len(tape)})
    return {"emitted": emitted, "panels": panels}


def replay_score(tapes, candidate, allowed=None):
    chart = dict(candidate["chart"])
    if len(candidate["chart"]) != len(LABELS) or set(chart) != set(LABELS) or chart[ANCHOR] != 0:
        raise ValueError("proposal chart left the declared anchored inventory")
    if not set(chart.values()) <= {0, -1}:
        raise ValueError("projection supplied a nonbinary color")
    total = 0
    for index, options in enumerate(tapes):
        phase = candidate["phases"][index]
        cut = candidate["cuts"][index]
        costs = []
        for p, tape in options:
            if allowed and index in (1, 2) and p != allowed[index - 1]:
                continue
            counts = [profile[0] for profile in profiles_for(tape, chart, 1)]
            marked = "".join({0: "-", 2: "+"}.get(value, "") for value in counts)
            links = sum(a == b for a, b in pairwise(marked))
            costs.append((32 * (counts.count(3) + max(0, links - 1)) + int(links > 0),
                          p, prefix_cuts([(c,) for c in counts], 1)))
        cost, best_phase, cuts = min(costs)
        if phase != best_phase or cut != (cuts[0] if cuts else None):
            raise ValueError("the native selection disagrees with scalar phase/cut replay")
        total += cost
    return total


def check_witness_arm(method, tapes, row):
    scored = 0
    for slot, proposal in enumerate(row["rows"]):
        expected = list(PAIRS[slot]) if method == "partitioned" else None
        if proposal["slot"] != slot or proposal["conditioned_pair"] != expected:
            raise ValueError("proposal escaped its fixed slot")
        candidate = proposal.get("candidate")
        if candidate is not None:
            cost = replay_score(tapes, candidate, expected)
            if cost != proposal["score"] or (cost < 32) != (proposal["status"] == "SAT"):
                raise ValueError("projection replay differs from the native grade")
            scored += 1
    selected = row["full"]
    if selected is None or row["cpu"] > PACKET_CAP:
        return {"grade": "UNKNOWN", "scored_proposals": scored}
    ranked = {slot: (pair, candidate) for slot, pair, candidate in choose_candidates(row["rows"])}
    pair, candidate = ranked[selected["slot"]]
    witness = selected["witness"]
    if list(pair) != selected["pair"] or selected["pair"] != witness["phases"][1:3]:
        raise ValueError("the full witness left its proposal's W1/E2 phases")
    changes = sum((dict(witness["chart"])[g] == 0) != (color == 0) for g, color in candidate["chart"])
    if changes > 2 or changes != selected["chart_changes"]:
        raise ValueError("the replayed lift exceeds its membership radius")
    evidence = replay_full(tapes, witness)
    if evidence["emitted"] != selected["emission"]["emitted"]:
        raise ValueError("the two physical implementations disagree on emitted cell count")
    return {"grade": "WITNESS", "scored_proposals": scored, "evidence": evidence}


def physical_clauses(formula, pair):
    fixed = []
    for index in (1, 2):
        tapes = formula.panels[index]
        mapping = {tape.phase: tape.gate for tape in tapes}
        if set(mapping) != set(PHASES) or mapping[pair[index - 1]] is None:
            raise ValueError("rejection branch does not specify exactly one physical phase")
        fixed.append((mapping[pair[index - 1]],))
    return [*formula.clauses, *fixed]


def recheck_proof(clauses, top, record, deadline):
    proof = record["proof"]
    path = GEN / "proofs" / proof["file"]
    if path.name != proof["file"] or path.stat().st_size != proof["bytes"] or digest(path) != proof["sha256"]:
        raise ValueError("the recorded proof bytes changed")
    if formula_hash(clauses) != record["formula_sha256"]:
        raise ValueError("physical reconstruction did not reproduce the proof formula")
    remaining = deadline - process_time()
    if remaining <= 0:
        return {"status": "UNKNOWN"}
    try:
        row = prior.check_rup(clauses, top, path, remaining)
    except ValueError:
        if not root_unit_conflict(clauses):
            raise
        row = {"status": "UNSAT", "method": "base-unit conflict", "verified_additions": 0}
    return row if process_time() <= deadline else {"status": "UNKNOWN"}


def check_rejection(tapes, row):
    started = process_time()
    deadline = started + 60
    branches = row["branches"]
    if [tuple(r["pair"]) for r in branches] != list(PAIRS[:len(branches)]):
        raise ValueError("rejection did not visit the frozen branch order")
    all_closed = (len(branches) == len(PAIRS) and row["cpu"] <= PACKET_CAP and
                  all(r["status"] == "UNSAT_CANDIDATE" for r in branches))
    if not all_closed:
        return {"grade": "UNKNOWN", "proofs": []}
    formula = projection(tapes, "two_phase")
    if [formula.size, len(formula.clauses)] != [row["variables"], row["clauses"]]:
        raise ValueError("independent framing changed the formula dimensions")
    replay = []
    for branch in branches:
        clauses = physical_clauses(formula, branch["pair"])
        replay.append(recheck_proof(clauses, formula.size, branch, deadline))
    closed = all(r["status"] == "UNSAT" for r in replay)
    return {"grade": "REJECT" if closed else "UNKNOWN", "proofs": replay,
            "audit_cpu": process_time() - started}


def sealed():
    outputs, seals = {}, {}
    sequence = [p["id"] for p in inputs()]
    for method in METHODS:
        path = GEN / f"{method}.json"
        seal = read(GEN / f"{method}_seal.json")
        if digest(path) != seal["sha256"]:
            raise ValueError("the recorded outcome commitment changed")
        rows = read(path)
        if [row["id"] for row in rows] != sequence or seal["rows"] != len(sequence):
            raise ValueError("sealed results have missing or reordered packet IDs")
        outputs[method] = {r["id"]: r for r in rows}
        seals[method] = seal
    return outputs, seals


def audit():
    start, wall = process_time(), perf_counter()
    outputs, seals = sealed()
    commitment = read(COMMIT)
    if digest(DOC_FREEZE) != commitment["note_sha256"]:
        raise ValueError("the frozen protocol snapshot changed")
    for path, digest_at_freeze in commitment["source_sha256"].items():
        if digest(ROOT / path) != digest_at_freeze:
            raise ValueError(f"source changed after freezing: {path}")
    rows = {}
    for packet in inputs():
        name, bodies = packet["id"], packet["bodies"]
        tapes = streaming_tapes(bodies)
        if tapes != prior.make_tapes(bodies, CHOICES):
            raise ValueError("the two independent physical readers disagree")
        rows[name] = {method: check_witness_arm(method, tapes, outputs[method][name])
                      for method in METHODS[:2]}
        rows[name]["reject"] = check_rejection(tapes, outputs["reject"][name])
    path = GEN / "audit.json"
    dump(path, {"utc": utc(), "rows": rows, "seals": seals, "cpu": process_time() - start,
                "wall": perf_counter() - wall})
    dump(GEN / "audit_seal.json", {"utc": utc(), "sha256": digest(path)})
    print("sealed independent grades", Counter(row["reject"]["grade"] for row in rows.values()), flush=True)


def check_match(positive, negative, ticket):
    if not valid(positive) or not valid(negative) or positive[1:] != negative[1:]:
        raise ValueError("a paired ticket changed an off-target panel or the declared framing")
    original, changed = positive[0], negative[0]
    stop = len(original) - (len(original) - TRIM) % 3
    if original[:TRIM] != changed[:TRIM] or original[stop:] != changed[stop:]:
        raise ValueError("a negative changed untested trim or tail")
    for offset in PHASES:
        if sorted(original[TRIM + offset:stop:3]) != sorted(changed[TRIM + offset:stop:3]):
            raise ValueError("a negative changed a phase-specific glyph histogram")
    copied = original.copy()
    for i, j in ticket["swaps"]:
        if not (TRIM <= i < stop and TRIM <= j < stop and (i - j) % 3 == 0):
            raise ValueError("a swap left its triplet phase column")
        copied[i], copied[j] = copied[j], copied[i]
    if copied != changed:
        raise ValueError("the exchange log did not reproduce the negative")
    chart = dict(ticket["witness"]["chart"])
    nominal_bodies, _ = nominal(ticket["seed"], ticket["phase_mode"], ticket["type"])
    if (nominal_bodies[1:] != positive[1:] or
            [chart[g] for g in nominal_bodies[0]] != [chart[g] for g in original]):
        raise ValueError("positive conditioning changed the declared class trace")
    tape = dict(streaming_tapes(negative)[0])[0]
    window = tape[ticket["first"]:ticket["first"] + ticket["width"]]
    labels = sorted({g for triple in window for g in triple})
    trials = 0
    for bits in product((-1, 0), repeat=len(labels)):
        candidate = dict(zip(labels, bits, strict=True))
        values = profiles_for(window, candidate, 1)
        if prefix_cuts(values, 1):
            raise ValueError("generation's local negative admitted a membership or cut")
        # A local cut nowhere can be fixed by moving the global cut out of this window.
        trials += len(window)
    return {"swaps": len(ticket["swaps"]), "independent_local_trials": trials,
            "changed_cells": sum(a != b for a, b in zip(original, changed, strict=True)),
            "conditioned_cells": sum(a != b for a, b in zip(nominal_bodies[0], original, strict=True))}


def compact(row, method):
    if method == "reject":
        return {**row, "branches": [{k: v for k, v in b.items() if k != "witness"}
                                   for b in row["branches"]]}
    return {**row, "rows": [{k: v for k, v in p.items() if k != "candidate"} for p in row["rows"]]}


def reveal():
    path = GEN / "audit.json"
    if digest(path) != read(GEN / "audit_seal.json")["sha256"]:
        raise ValueError("independent grades must be sealed before reveal")
    evaluation = read(path)
    outputs, seals = sealed()
    if evaluation["seals"] != seals or digest(ANSWERS) != read(COMMIT)["answers_sha256"]:
        raise ValueError("outcome or answer commitment changed")
    truth = read(ANSWERS)
    regenerated, answer_replay = draw(truth["seed"])
    from json import dumps
    if regenerated != inputs() or dumps(answer_replay, sort_keys=True) != dumps(truth, sort_keys=True):
        raise ValueError("fresh-ticket seed replay did not reproduce inputs and truth")
    packets = {p["id"]: p["bodies"] for p in regenerated}
    grades = evaluation["rows"]
    totals = {method: Counter() for method in METHODS}
    transitions, groups = Counter(), defaultdict(Counter)
    matched, pair_rows = Counter(), []
    for ticket in truth["tickets"]:
        plant, negative = (p["id"] for p in ticket["packets"])
        rows = {"ticket": ticket["ticket"], "plant": plant, "negative": negative,
                "kind": ticket["kind"], "type": ticket["type"], "phase_mode": ticket["phase_mode"],
                "conditioning_draws": ticket["conditioning_draws"],
                "negative_draws": ticket.get("negative_draws"), "missing": ticket.get("missing")}
        if plant in packets:
            plant_tapes = streaming_tapes(packets[plant])
            evidence = replay_full(plant_tapes, ticket["witness"])
            rows["planted"] = {"witness": ticket["witness"], "evidence": evidence}
            required = [i for i, r in enumerate(evidence["panels"]) if not r["continuous"]]
            selected = [i for i, cut in enumerate(ticket["witness"]["cuts"]) if cut is not None]
            if required != selected or len(selected) != (ticket["type"] == "reset"):
                raise ValueError("synthetic plant did not preserve the one-reset stratum")
        if negative in packets:
            rows["match"] = check_match(packets[plant], packets[negative], ticket)
            matched.update(rows["match"])
        else:
            matched["missing"] += 1

        both = []
        for method in METHODS:
            positive_grade = grades.get(plant, {}).get(method, {}).get("grade")
            negative_grade = grades.get(negative, {}).get(method, {}).get("grade")
            # A missing partner is a miss even if the remaining packet was solvable.
            complete = negative in packets
            if method == "reject":
                totals[method]["negative"] += complete and negative_grade == "REJECT"
                totals[method]["wrong"] += positive_grade == "REJECT"
                groups[(method, ticket["kind"])]["negative"] += complete and negative_grade == "REJECT"
            else:
                passed = complete and positive_grade == "WITNESS"
                totals[method]["positive"] += passed
                totals[method]["wrong"] += negative_grade == "WITNESS"
                totals[method]["complete_pairs"] += passed and grades[negative]["reject"]["grade"] == "REJECT"
                groups[(method, ticket["type"])]["positive"] += passed
                groups[(method, "phase_" + ticket["phase_mode"])]["positive"] += passed
                both.append(passed)
        transitions[f"{int(both[0])}{int(both[1])}"] += 1
        pair_rows.append(rows)
    audit_meta = {k: v for k, v in evaluation.items() if k != "rows"}
    result = {"utc": utc(), "cohort": read(COMMIT), "seals": seals, "audit": audit_meta,
              "seed": truth["seed"], "totals": totals, "matched": matched, "pairs": pair_rows,
              "transitions": transitions, "strata": {"/".join(k): v for k, v in groups.items()},
              "independent_rows": grades,
              "raw": {method: [compact(r, method) for r in outputs[method].values()] for method in METHODS}}
    result["pass"] = (totals["unsplit"]["positive"] >= 18 and totals["reject"]["negative"] >= 18
                      and not any(g["wrong"] for g in totals.values()))
    dump(RESULTS / "benchmark.json", result)
    print("revealed", dict(totals), transitions, "pass", result["pass"], flush=True)


def literal(profiles, classes):
    def feasible(segment):
        entries = [(0,), (1,)] if classes == 1 else [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
        for start in entries:
            state = start
            for counts in segment:
                state = tuple(before + 1 - count for before, count in zip(state, counts, strict=True))
                if any(c not in (0, 1) for c in state):
                    break
            else:
                return True
        return False

    candidates = [None] if feasible(profiles) else []
    candidates.extend(i for i in range(1, len(profiles)) if feasible(profiles[:i]) and feasible(profiles[i:]))
    return candidates


def qualify():
    start = process_time()
    counts = Counter()
    full_profiles = [p for p in product(range(4), repeat=3) if sum(p) == 3]
    for classes, events, stop in ((1, [(i,) for i in range(4)], 6), (3, full_profiles, 4)):
        for length in range(stop + 1):
            for word in product(events, repeat=length):
                interval_input = [p[0] for p in word] if classes == 1 else word
                expected = literal(word, classes)
                if expected != prefix_cuts(word, classes) or expected != list(interval_options(interval_input, classes)):
                    raise ValueError("exhaustive reset oracles disagree")
                counts[f"words_{classes}"] += 1
                counts[f"cut_queries_{classes}"] += max(1, length)
    labels = tuple(range(5))
    charts = {
        1: [dict(enumerate((0, *tail))) for tail in product((-1, 0), repeat=4)],
        3: [dict(enumerate((0, *tail))) for tail in product(PHASES, repeat=4) if set(tail) >= {1, 2}],
    }
    rng = Random(316000)
    choices = ((0,), PHASES, PHASES)
    for index in range(16):
        if index % 2:
            bodies = [[rng.randrange(5) for _ in range(rng.randrange(9, 20))] for _ in choices]
        else:
            bodies = [[0, 2, 3, 0, 1, 2, 1, 0, 2, 3, 2, 1], [1, 2, 3] * 4, [0, 2, 4] * 3]
            bodies[1][:0] = [4] * (index // 2 % 3)
            bodies[2][:0] = [1] * (index // 4 % 3)
        tapes = streaming_tapes(bodies, choices, trim=0)
        for classes, menu in charts.items():
            formula = (projection(tapes, "two_phase", labels, 0) if classes == 1
                       else assemble_links(tapes, labels, 0))
            for pair in PAIRS:
                branches = [dict(tapes[0])[0], dict(tapes[1])[pair[0]], dict(tapes[2])[pair[1]]]
                with Minisat22(bootstrap_with=physical_clauses(formula, pair)) as solver:
                    compatible = False
                    for chart in menu:
                        expected = all(literal(profiles_for(tape, chart, classes), classes) for tape in branches)
                        actual = solver.solve(assumptions=formula.assumptions(chart))
                        if expected != actual:
                            raise ValueError("CNF chart/phase query disagreed with literal exhaustion")
                        compatible |= expected
                        counts[f"chart_queries_{classes}"] += 1
                    if solver.solve() != compatible:
                        raise ValueError("free chart/phase query disagreed with literal exhaustion")
                    counts[f"free_queries_{classes}"] += 1

    body = [[0, 2, 3, 0, 1, 2, 1, 0, 2, 3, 2, 1]]
    tape = streaming_tapes(body, ((0,),), trim=0)
    chart = [(0, 0), (1, 0), (2, 1), (3, 2), (4, 2)]
    legal = {"chart": chart, "phases": [0], "cuts": [2]}
    replay_full(tape, legal, labels, anchor=0)
    for corrupt in [
        {**legal, "cuts": [None]}, {**legal, "cuts": [0]}, {**legal, "cuts": [1]},
        {**legal, "phases": [1]}, {**legal, "chart": [*chart[:-1], chart[-2]]},
        {**legal, "chart": [(0, 1), *chart[1:]]},
        {**legal, "chart": [(0, 0), (1, 0), (2, 0), (3, 1), (4, 2)]},
    ]:
        try:
            replay_full(tape, corrupt, labels, anchor=0)
        except ValueError:
            counts["corrupt_witnesses_rejected"] += 1
        else:
            raise ValueError("deliberate witness corruption was accepted")
    dump(RESULTS / "qualification.json", {"utc": utc(), "cpu": process_time() - start, "counts": counts})
    print("qualified", counts, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "audit", "reveal"))
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    {"qualify": qualify, "audit": audit, "reveal": reveal}[args.stage]()


if __name__ == "__main__":
    main()
