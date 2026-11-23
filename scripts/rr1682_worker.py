"""Single-process stock and support-cube practice solvers and tiny exact checks."""

from collections import Counter
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch

import br1619_prefix as stock
import cb1654_worker as recursive
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
import cu1651_worker as cubes
from fm1577_common import awake, read, replay, write
from fm1577_encoding import assumptions
from ls1649_checks import layout
from sc1409_replay_sat import TRUE
from sc1409_sat import FixedValues, SEED
from sm1645_checks import enumerate_sat, finite, fingerprint, packet
from sm1645_prefix import key_projection, restrict_worker


def rare_lookahead(solver, pool):
    frequency = Counter(x for body in pool.case.crib for x in body)
    order = sorted(frequency, key=lambda letter: (frequency[letter], letter))
    chosen, tested, forced = [], 0, 0
    for letter in order:
        count = 0
        for site in range(pool.n):
            literal = cubes.support(pool, letter, site)
            if abs(literal) == TRUE:
                continue
            tested += 1
            branches = [solver.propagate(assumptions=[sign*literal]) for sign in (1, -1)]
            if not all(ok and trail for ok, trail in branches):
                forced += 1
                continue
            chosen.append(dict(letter=letter, count=frequency[letter], site=site, literal=literal,
                               propagated=[len(trail) for _, trail in branches]))
            count += 1
            if len(chosen) == cubes.DEPTH or count == cubes.PER_LETTER:
                break
        if len(chosen) == cubes.DEPTH:
            break
    return chosen, dict(used_letters=order, tested=tested, forced=forced)


def cube_search(mode, output, started, deadline, crop):
    restrict_worker([crop, output, output.with_suffix(".json.tmp")])
    query = read(crop)

    def publish(row):
        key = row.get("certificate")
        proof = stock.independent_positions(query, key) if key is not None else None
        write(output, row | dict(independent_replay=proof,
                                 first_verified_awake_seconds=awake()-started if proof else None))

    if mode == "rare":
        with patch.object(cubes, "lookahead", rare_lookahead):
            cubes.search(query, deadline, publish)
    else:
        root_depth = None
        child_lookahead = recursive.child_lookahead

        def record_root(solver, pool):
            nonlocal root_depth
            plan, stats = cubes.lookahead(solver, pool)
            root_depth = len(plan)
            return plan, stats

        def two_levels(solver, pool, prefix, guard):
            if len(prefix) > root_depth:
                return [], True
            return child_lookahead(solver, pool, prefix, guard)

        with patch.multiple(recursive, lookahead=record_root, child_lookahead=two_levels):
            recursive.search(query, deadline, publish)


def exact_partition(query, mode, stop):
    def guard():
        if awake() >= stop - .5:
            raise TimeoutError("Tiny projected-key enumeration capped")

    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool = cubes.eager_pool(solver, query)
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        rank = rare_lookahead if mode == "rare" else cubes.lookahead
        plan = rank(solver, pool)[0] if solver.propagate()[0] else []
        splits = tuple(row["literal"] for row in plan)
        roots, pruned, _ = cubes.up_filter(solver, splits, guard)
        leaves = []
        for root in roots:
            if mode == "rare":
                leaves.append(root)
                continue
            children, consistent = recursive.child_lookahead(solver, pool, root, guard)
            if consistent:
                surviving, _, _ = recursive.partition(solver, root, children, guard)
                leaves.extend(surviving)
        seen = set()
        for leaf in leaves:
            while solver.solve(assumptions=list(leaf)):
                guard()
                assert all(lit in values for lit in leaf)
                key = key_projection(pool, values)
                assert replay(query, key | dict(plaintext=query["crib"]), "W4") == len(query["crib"])
                projected = fingerprint(key)
                assert projected not in seen
                seen.add(projected)
                pins = assumptions(pool, key["q"], key["T"])
                pool.formula.add(*(-lit for lit in pins if lit != TRUE))
        return seen, dict(root_indicators=len(splits), root_survivors=len(roots),
                          unit_refuted=cubes.covered(len(splits), pruned), candidate_leaves=len(leaves))


def tiny_shuffle(query, body):
    lines = [row[:] for row in query["ciphertext"]]
    target = lines[body]
    sibling = next(i for i, row in enumerate(query["crib"])
                   if i != body and row[:2] == query["crib"][body][:2])
    assert target[:2] == lines[sibling][:2]
    for at in range(2, len(target)):
        if target[at] == target[1]:
            continue
        trial = target[:]
        trial[1], trial[at] = trial[at], trial[1]
        if all(a != b for a, b in zip(trial, trial[1:])):
            lines[body] = trial
            return query | dict(ciphertext=lines)
    raise ValueError("No deterministic repeat-free contradictory tiny shuffle")


def exactness(output, mode, stop):
    q, rows = [1, 0, 3, 2], [[0, 1, 2, 3], [1, 2, 3, 0]]
    p = packet(q, rows, [[0]*24 + [1, 1, 0, 1, 0]*3, [0]*34] + [[0]*k for k in range(25, 32)])
    bad = packet(q, rows, [[0]*28, [0]*28])
    bad["ciphertext"][1][-1] = (bad["ciphertext"][1][-1]+1) % 4
    p5 = packet([4, 1, 0, 3, 2], [[1, 2, 3, 0, 4]], [[0]*31, [0]*26])
    p3 = packet([1, 2, 0], [[1, 2, 0], [0, 2, 1]], [[0, 1]*18, [1, 0]*16, [0, 0], [1]])
    tests = [("nine_shared_openings", p), ("late_contradiction", bad),
             ("width_bound", p5), ("reindexed_paths", p3),
             ("shuffle_openings", tiny_shuffle(p, 1)), ("shuffle_width", tiny_shuffle(p5, 0))]
    results = []
    for name, query in tests:
        assert awake() < stop
        literal, tested = finite(layout(query))
        eager, _ = enumerate_sat(query, False)
        split, partition = exact_partition(query, mode, stop)
        assert literal == eager == split, (name, len(literal), len(eager), len(split))
        assert not name.startswith("shuffle") or not literal
        results.append(dict(case=name, literal_key_trials=tested, projected_keys=len(literal), **partition))
    write(output, dict(status="PASS", cases=results))


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    mode, target, started, deadline, crop = sys.argv[1:]
    output, crop = Path(target), Path(crop)
    start, stop = float(started), float(deadline)
    if mode == "stock":
        stock.search(output, stop, stop-start, crop, None)
    elif mode in ("rare", "flat"):
        cube_search(mode, output, start, stop, crop)
    else:
        assert mode in ("exact-rare", "exact-flat")
        exactness(output, mode.split("-")[1], stop)


if __name__ == "__main__":
    main()
