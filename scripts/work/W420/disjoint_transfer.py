"""A strict joint-wheel diagnostic requiring disjoint physical forecast edges."""

import argparse
import json
import random
from collections import Counter, defaultdict
from itertools import accumulate, combinations
from pathlib import Path
from time import perf_counter, process_time

import wheel
from joint_transfer import NODE_CAP, edges_for, graph_obstruction, paired_candidates, verify_obstruction
from replay import OUT, P, PANELS, physical_bodies
from threshold_controls import different, independent_capacity


CPU_CAP = 600
THRESHOLD = 12


def reconcile_sets(left, right, threshold):
    return independent_capacity(left, right) >= threshold


def countable_edges(edges, excluded):
    return {edge[:2] for edge in edges} - excluded


def search_pair(e1, heldouts, deadline):
    excluded = {e1[0][:2], e1[1][:2]}
    eligible = [countable_edges(edges, excluded) for edges in heldouts]
    checked = Counter()
    if not reconcile_sets(*eligible, THRESHOLD):
        return "capacity_reject", checked
    inverse = [0] + [pow(i, -1, P) for i in range(1, P)]

    def compatible(rows):
        reason = graph_obstruction(rows, P, inverse)
        if reason is None:
            return True
        verify_obstruction(rows, reason, P)
        checked[reason[0]] += 1
        return False

    if not compatible(e1):
        return "certificate_reject", checked
    active = []
    for relation, weights in paired_candidates(*heldouts):
        if process_time() >= deadline:
            return "cap", checked
        edge = relation[:2]
        if edge in excluded:
            continue
        if not compatible([*e1, relation]):
            continue
        available = tuple(frozenset({edge}) if weight else frozenset() for weight in weights)
        active.append((relation, available))

    suffix = [(frozenset(), frozenset()) for _ in range(len(active) + 1)]
    for i in range(len(active) - 1, -1, -1):
        left, right = active[i][1]
        suffix[i] = left | suffix[i + 1][0], right | suffix[i + 1][1]
    selected = list(e1)

    def branch(i, left, right):
        if checked["nodes"] >= NODE_CAP or process_time() >= deadline:
            return "cap"
        checked["nodes"] += 1
        if reconcile_sets(left, right, THRESHOLD):
            return "unresolved"
        possible_left, possible_right = suffix[i]
        if not reconcile_sets(left | possible_left, right | possible_right, THRESHOLD):
            checked["capacity_prunes"] += 1
            return "certificate_reject"
        relation, (seen_left, seen_right) = active[i]
        selected.append(relation)
        if compatible(selected):
            include = branch(i + 1, left | seen_left, right | seen_right)
            if include != "certificate_reject":
                selected.pop()
                return include
        selected.pop()
        return branch(i + 1, left, right)

    return branch(0, frozenset(), frozenset()), checked


def placement(bodies, ranks, start, deadline, prior_panels=None):
    equations = {p: edges_for(bodies[p], start, ranks) for p in PANELS}
    results = []
    for left, right in combinations(PANELS[1:], 2):
        if prior_panels and min(prior_panels[p]["ceiling"] for p in (left, right)) < THRESHOLD:
            results.append({"holdouts": [left, right], "status": "excluded_by_C"})
            continue
        status, counts = search_pair(equations["east1"], [equations[left], equations[right]], deadline)
        results.append({"holdouts": [left, right], "status": status, "checks": counts})
        if status == "unresolved":
            return "unresolved", results
    if any(v["status"] == "cap" for v in results):
        return "cap", results
    return "excluded", results


def exhaustive_capacity():
    subsets = [set(subset) for size in range(7) for subset in combinations(range(6), size)]
    checked = 0
    for first in subsets:
        for second in subsets:
            for threshold in range(4):
                expected = any(len(second - set(choose)) >= threshold for choose in combinations(first, threshold))
                assert reconcile_sets(first, second, threshold) == expected
                checked += 1
    return checked


def synthetic_controls(deadline):
    rng = random.Random(4201208)
    sources, by_source, _ = wheel.source_menu()
    picked = rng.sample([s["id"] for s in sources if s["length_codepoints"] == 19], 24)
    rows = []
    start = 9
    for crib in picked:
        trial = rng.choice(by_source[crib])
        length = len(trial.ranks)
        a = rng.randrange(1, P)
        b = rng.choice([b for b in range(P) if all((a * rank + b) % P for rank in trial.ranks)])
        steps = [(a * rank + b) % P for rank in trial.ranks]
        shuffled = [v for v in range(P) if v != 66]
        rng.shuffle(shuffled)
        shuffled.insert(66, 66)
        for attempt in range(1, 1001):
            before_end = start + length
            positive = {}
            eligible = []
            for panel in PANELS:
                filler = [rng.randrange(1, P) for _ in range(wheel.LENGTHS[panel] - 1)]
                if panel == "east1":
                    filler[start - 1:before_end - 1] = steps
                elif panel != "east5":
                    good = {0, 1, 2, 3, 4, *rng.sample(range(5, length), 7)}
                    actual = [v if i in good else different(v, rng) for i, v in enumerate(steps)]
                    filler[start - 1:before_end - 1] = actual
                nums = [v % P for v in accumulate([66, *filler])]
                observed = [shuffled[x] for x in nums]
                positive[panel] = observed
                if panel == "east1":
                    excluded = {(observed[t - 1], observed[t]) for t in (start, start + 1)}
                elif panel != "east5":
                    good_edges = {(observed[t - 1], observed[t]) for t in range(start, before_end)
                                  if (nums[t] - nums[t - 1]) % P == steps[t - start]}
                    eligible.append(good_edges - excluded)
            if reconcile_sets(*eligible, THRESHOLD):
                break
        else:
            raise AssertionError("could not generate disjoint supplied evidence")
        clone = positive.copy()
        for panel in ("west4", "east5"):
            observed = positive["east4"][:before_end]
            tail = [rng.randrange(1, P) for _ in range(wheel.LENGTHS[panel] - before_end)]
            previous = shuffled.index(observed[-1])
            clone[panel] = observed + [shuffled[v % P] for v in accumulate([previous, *tail])][1:]
        yes, true_pairs = placement(positive, trial.ranks, start, deadline)
        no, clone_pairs = placement(clone, trial.ranks, start, deadline)
        assert yes == "unresolved" and no == "excluded"
        assert len(clone_pairs) == 3 and all(rec["status"] == "capacity_reject" for rec in clone_pairs)
        rows.append({"source": crib, "alphabet": trial.alphabet, "attempt": attempt,
                     "positive": true_pairs, "cloned_decoy": clone_pairs})
    return {"cases": rows, "positives_survive": len(rows), "cloned_decoys_rejected": len(rows)}


def run_controls():
    start = perf_counter()
    deadline = process_time() + CPU_CAP
    return {"capacity_checks": exhaustive_capacity(), "synthetic": synthetic_controls(deadline),
            "script_sha256": wheel.sha256(Path(__file__)), "seconds": perf_counter() - start}


def run_eye():
    start = perf_counter()
    cpu_start = process_time()
    deadline = cpu_start + CPU_CAP
    controls = wheel.load_json(OUT / "disjoint_controls.json")
    assert controls["script_sha256"] == wheel.sha256(Path(__file__))
    assert controls["synthetic"]["positives_survive"] == controls["synthetic"]["cloned_decoys_rejected"] == 24
    prior = wheel.load_json(OUT / "affine_chart_eye.json")
    bodies, _ = physical_bodies()
    _, _, groups = wheel.source_menu()
    by_start = defaultdict(Counter)
    rows = []
    for rec in sorted(prior["rows"], key=lambda v: (v["start"], v["class"])):
        if not rec["transfer_unresolved"]:
            continue
        placement_start = rec["start"]
        if process_time() >= deadline:
            status, details = "global_cap_unrun", []
        else:
            status, details = placement(bodies, groups[rec["class"]][0].ranks, placement_start, deadline, rec["panels"])
        by_start[placement_start][status] += 1
        rows.append({"start": placement_start, "class": rec["class"], "status": status, "pairs": details})
    return {"rows": rows, "by_start": by_start, "wall_seconds": perf_counter() - start,
            "cpu_seconds": process_time() - cpu_start, "cap_nodes_per_pair": NODE_CAP, "cap_cpu_seconds": CPU_CAP}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    if args.stage == "controls":
        result = run_controls()
        wheel.save_json(OUT / "disjoint_controls.json", result)
        print(json.dumps({"capacity_checks": result["capacity_checks"], "seconds": result["seconds"]}))
    else:
        result = run_eye()
        wheel.save_json(OUT / "disjoint_eye.json", result)
        print(json.dumps({key: value for key, value in result.items() if key != "rows"}))


if __name__ == "__main__":
    main()
