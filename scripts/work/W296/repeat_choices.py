"""Classify ambiguity of minimum repeated-label releases using certified dual slack."""

from collections import Counter
from itertools import combinations
import json
import random
import resource
from time import monotonic, process_time

from algebra import set_bits
from frontier import bits_used, xor_graph
from inputs import RESULTS, eyes, retained_ids, save
from joint_repair import DENOMINATOR
from repeat_repair import audit, equations, forbidden, packet, replay_support, search, separation, upper

SEED = 2026120429614
STATE_CAP = 100_000
CANDIDATE_CAP = 8000


class Cap(Exception):
    pass


def dual_menu(position_count, dual, size):
    support = [sum(1 << i for i in subset) for subset, _ in dual]
    weights = [w for _, w in dual]
    load = [0] * position_count
    incident = [0] * position_count
    for j, (row, value) in enumerate(dual):
        assert value > 0
        for i in row:
            load[i] += value
            incident[i] |= 1 << j
    slack = [DENOMINATOR - mass for mass in load]
    assert all(x >= 0 for x in slack)
    gap = size * DENOMINATOR - sum(weights)
    possible = sum(1 << i for i, cost in enumerate(slack) if cost <= gap)
    return support, weights, incident, slack, gap, possible


def anchored_candidates(position_count, dual, size):
    supports, weights, incident, slack, gap, possible = dual_menu(position_count, dual, size)
    if gap < 0:
        return set(), True, 0
    full = (1 << len(supports)) - 1
    visited = set()
    leaves = set()

    def visit(selected, hit, spending, count):
        if selected in visited:
            return
        visited.add(selected)
        if len(visited) > STATE_CAP:
            raise Cap
        if count == size:
            if hit == full:
                leaves.add(selected)
                if len(leaves) > CANDIDATE_CAP:
                    raise Cap
            return
        eligible = 0
        costs = {}
        for i in set_bits(possible & ~selected):
            price = slack[i] + sum(weights[j] for j in set_bits(incident[i] & hit))
            if spending + price <= gap:
                eligible |= 1 << i
                costs[i] = price
        if bits_used(eligible) < size - count:
            return
        unseen = full ^ hit
        if unseen:
            narrow = min((supports[j] & eligible for j in set_bits(unseen)), key=bits_used)
        else:
            narrow = eligible
        for i in set_bits(narrow):
            visit(selected | (1 << i), hit | incident[i], spending + costs[i], count + 1)

    try:
        visit(0, 0, 0, 0)
    except Cap:
        return leaves, False, len(visited)
    return leaves, True, len(visited)


def ordered_candidates(position_count, dual, size):
    supports, weights, incident, slack, gap, possible = dual_menu(position_count, dual, size)
    if gap < 0:
        return set(), True, 0
    universe = list(set_bits(possible))[::-1]
    tail_hits = [0] * (len(universe) + 1)
    for idx in range(len(universe) - 1, -1, -1):
        tail_hits[idx] = tail_hits[idx + 1] | incident[universe[idx]]
    full = (1 << len(supports)) - 1
    candidates = set()
    visits = 0

    def branch(start, cardinality, selected, touched, debt):
        nonlocal visits
        visits += 1
        if visits > STATE_CAP:
            raise Cap
        if cardinality == 0:
            if touched == full:
                candidates.add(selected)
                if len(candidates) > CANDIDATE_CAP:
                    raise Cap
            return
        if touched | tail_hits[start] != full:
            return
        for idx in range(start, len(universe) - cardinality + 1):
            i = universe[idx]
            charge = slack[i] + sum(weights[j] for j in set_bits(touched & incident[i]))
            if debt + charge <= gap:
                branch(idx + 1, cardinality - 1, selected | (1 << i), touched | incident[i], debt + charge)

    try:
        branch(0, size, 0, 0, 0)
    except Cap:
        return candidates, False, visits
    return candidates, True, visits


def examine(records, row_count, exact):
    fixed, nodes, groups, optional = packet(records, row_count)
    assert exact["verified_lower"] == exact["verified_upper"]
    size = exact["verified_lower"]
    entries = [(tuple(i for i, coeff in item["terms"] if coeff == 1), item["numerator"]) for item in exact["dual"]]
    audit(records, row_count, exact)
    _, _, _, _, gap, possible = dual_menu(len(optional), entries, size)

    first, complete, initial_states = anchored_candidates(len(optional), entries, size)
    second, independently, alt_states = ordered_candidates(len(optional), entries, size)
    if complete and independently:
        assert first == second
    if complete:
        assert second <= first
    if independently:
        assert first <= second
    exact_menu = complete or independently
    candidates = first | second

    planted = sum(1 << i for i in exact["released"])
    if exact_menu:
        assert planted in candidates
    candidates.add(planted)
    yes, no = {}, {}
    valid = invalid = 0
    learnt = {}
    anchor_for = [nodes[node][:2] for node in optional]
    ordered = [planted, *sorted(candidates - {planted})]
    for mask in ordered[:CANDIDATE_CAP]:
        released = set(set_bits(mask))
        assert len(released) == size and all(released & set(clause) for clause, _ in entries)
        if any(mask & blocker == 0 for blocker in learnt):
            invalid += 1
            continue
        arrows = equations(fixed, groups, optional, released)
        _, classes = xor_graph(arrows, len(nodes), list(range(len(arrows))))
        if next(forbidden(classes, nodes), None) is not None:
            witnesses = separation(fixed, nodes, groups, optional, released, {})
            assert witnesses
            blocker, proof = witnesses[0]
            key = sum(1 << pos for pos in blocker)
            assert not mask & key
            assert {nodes[i][:2] for i in replay_support(fixed, nodes, proof)} == {
                anchor_for[i] for i in blocker
            }
            learnt[key] = proof
            invalid += 1
        else:
            assert upper(fixed, groups, nodes, optional, released) == size
            valid += 1
            for i in range(len(optional)):
                outcomes = yes if i in released else no
                outcomes.setdefault(i, sorted(released))

    proved_complete = complete and independently and len(candidates) <= CANDIDATE_CAP
    assert valid
    result = {
        "both_complete": proved_complete, "candidate_sets_seen": len(candidates),
        "dual_gap_numerator": gap, "dual_ineligible": [i for i in range(len(optional)) if not possible & (1 << i)],
        "branch_states": initial_states, "independent_branch_states": alt_states,
        "verified_surviving_minimum_sets": valid, "verified_excluded_candidate_sets": invalid,
        "optional_in_verified_minima": sorted(yes.keys() & no.keys()),
        "mandatory_if_complete": sorted(yes.keys() - no.keys()) if proved_complete else None,
        "impossible_if_complete": sorted(no.keys() - yes.keys()) if proved_complete else None,
        "first_support_when_released": yes, "first_support_when_unreleased": no,
        "cut_physical_supports": learnt,
    }
    return result


def qualify():
    rng = random.Random(SEED)
    summary = Counter()
    for _ in range(24):
        count = rng.randint(5, 10)
        dual = [(rng.sample(range(count), rng.randint(2, 4)), rng.randint(10_000, 110_000))
                for _ in range(rng.randint(2, 8))]
        for size in range(count + 1):
            exact = {
                sum(1 << j for j in picked) for picked in combinations(range(count), size)
                if all(set(picked) & set(row) for row, _ in dual)
            }
            a, complete, n = anchored_candidates(count, dual, size)
            b, independently, m = ordered_candidates(count, dual, size)
            assert complete and independently and a == b == exact
            summary["exact_cover_sizes"] += 1
            summary["sets_by_literal_oracle"] += len(exact)
    for anchors in (0, 1, 2):
        physical = []
        for ordinal in range(anchors + 1):
            a = ("A", 2 * ordinal, 2 * ordinal)
            b = ("B", ordinal, ordinal)
            c = ("C", ordinal, ordinal)
            d = ("A", 2 * ordinal + 1, 2 * ordinal if ordinal < anchors else 2 * ordinal + 1)
            physical.extend((3 * ordinal + row, row, edge)
                            for row, edge in enumerate(((a, b), (b, c), (d, c))))
        solution = search(physical, 3, SEED + anchors, breadth=8, rounds=16, limit=2)
        result = examine(physical, 3, solution)
        assert result["both_complete"] and result["verified_surviving_minimum_sets"] == 2 ** anchors
        assert not result["mandatory_if_complete"]
        summary["repeat_geometry_controls"] += 1
    return dict(summary)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    wall, cpu = monotonic(), process_time()
    q = qualify()
    passages, primary, _, catalogue = eyes()
    out = {}
    for trim in (0, 4):
        ids = retained_ids(primary, passages, trim, -1)
        records = [(i, primary[i].row, [
            (c["panel"], c["body"], c["label"])
            for c in catalogue["incidences_by_id"][i]["cells"]
        ]) for i in ids]
        known = json.loads((RESULTS / f"repeat_trim{trim}.json").read_text())
        result = examine(records, len(passages), known)
        out[trim] = result
        print(trim, {key: result[key] for key in ("both_complete", "candidate_sets_seen",
                    "verified_surviving_minimum_sets", "mandatory_if_complete")}, flush=True)
    save("repeat_choices.json", {
        "seed": SEED, "qualification": q, "eyes": out,
        "timing": {"seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu}
    })


if __name__ == "__main__":
    main()
