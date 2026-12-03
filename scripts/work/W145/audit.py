"""Audit the sealed output before opening any withheld data."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
from time import process_time

from settings import GENERATED, RESULTS, digest, read_json, rng_for, write_json
from solver import Budget, Orthomorphism, RankProblem
from verify import sealed_audit


AUDIT_CPU = 150


def all_keys(p):
    return [
        key for key in permutations(range(p))
        if len({(y - d) % p for d, y in enumerate(key)}) == p
    ]


def brute_local(rows, ranks, p):
    triples = {
        ((ranks[b] - s) % p, (t - s) % p, (t - ranks[b]) % p)
        for s, b, t in rows
    }
    return all(len({triple[i] for triple in triples}) == len(triples) for i in range(3))


def brute_assignments(rows, keys, p):
    names = sorted({name for _, name, _ in rows})
    locals_, exact = set(), []
    for values in permutations(range(1, p), len(names) - 1):
        vector = (0,) + values
        ranks = dict(zip(names, vector))
        if not brute_local(rows, ranks, p):
            continue
        locals_.add(vector)
        for key in keys:
            if all((s + key[(ranks[b] - s) % p]) % p == t for s, b, t in rows):
                exact.append((ranks, key))
    return names, locals_, exact


def key_gaps(p, keys, deadline):
    checked = 0
    impossible = 0
    first_gap = None
    for degree in (2, 3):
        for ds in combinations(range(p), degree):
            for ys in permutations(range(p), degree):
                if len({(y - d) % p for d, y in zip(ds, ys)}) != degree:
                    continue
                partial = dict(zip(ds, ys))
                expected = any(all(key[d] == y for d, y in partial.items()) for key in keys)
                result = Orthomorphism(p, partial).complete(Budget(deadline, 0, 100000, 0))
                assert (result is not None) == expected
                checked += 1
                impossible += not expected
                if not expected and first_gap is None:
                    first_gap = partial
    if first_gap is not None:
        # A separate one-transition reset for each row fixes this partial even with a hidden rank.
        rows = [((-d) % p, 0, (y - d) % p) for d, y in first_gap.items()]
        problem = RankProblem(rows, p)
        budget = Budget(deadline, 100000, 100000, 100000)
        assert list(problem.assignments(budget)) == [{0: 0}]
        assert problem.find(budget) is None
    return checked, impossible, first_gap is not None


def reduced_order(deadline):
    totals = Counter()
    for p in (5, 7):
        keys = all_keys(p)
        totals[f"orthomorphisms_order_{p}"] = len(keys)
        partials, impossible, weighted = key_gaps(p, keys, deadline)
        totals["distinct_partials"] += partials
        totals["incompletable_partials"] += impossible
        totals["explicit_rank_consistent_gap_controls"] += weighted
        for index in range(128):
            rng = rng_for(str(p), index, "exhaustive-oracle", "audit")
            key, second_key = rng.sample(keys, 2)
            ranks = dict(enumerate((0, *rng.sample(range(1, p), 2))))
            rows = []
            for window in range(2):
                start = rng.randrange(p)
                for _ in range(2 + index % 4):
                    b = rng.randrange(3)
                    theta = second_key if window == 1 and index % 5 == 2 else key
                    next_state = (start + theta[(ranks[b] - start) % p]) % p
                    rows.append((start, b, next_state))
                    start = next_state
            if index % 5 == 1:
                s, b, t = rows[1]
                rows[1] = (s, (b + 1) % 3, t)
            if index % 5 == 3:
                s, b, t = rows[-1]
                rows[-1] = (s, b, (t + 1) % p)
            if index % 5 == 4:
                left, right = rng.sample(range(p), 2)
                remap = list(range(p))
                remap[left], remap[right] = right, left
                rows = [(remap[s], b, remap[t]) for s, b, t in rows]
            names, expected_local, expected_exact = brute_assignments(rows, keys, p)
            problem = RankProblem(rows, p)
            budget = Budget(deadline, 100000, 100000, 100000)
            actual_local = {
                tuple(r[b] for b in names) for r in problem.assignments(budget)
            }
            assert actual_local == expected_local
            actual = problem.find(budget)
            assert (actual is not None) == bool(expected_exact)
            totals["packets"] += 1
            totals["local_rank_assignments"] += len(actual_local)
            totals["joint_rank_key_assignments"] += len(expected_exact)
            totals["incompletable_packets"] += bool(expected_local) and not expected_exact
            if actual is None:
                continue
            initial = rows[-1][2]
            suffix = [rng.choice(names), 4, rng.choice(names)]
            possible = [set() for _ in suffix]
            for rank_map, legal_key in expected_exact:
                for held_rank in sorted(set(range(p)) - set(rank_map.values())):
                    with_held_name = rank_map | {4: held_rank}
                    start = initial
                    for i, name in enumerate(suffix):
                        start = (start + legal_key[(with_held_name[name] - start) % p]) % p
                        possible[i].add(start)
            for i, choices in enumerate(possible):
                reference = min(choices)
                alternative = problem.alternative_cell(budget, initial, suffix[:i + 1], reference)
                assert (alternative is not None) == (len(choices) > 1)
                totals["hidden_cell_queries"] += 1
                totals["forced_hidden_cells"] += len(choices) == 1
    assert totals["incompletable_partials"] and totals["explicit_rank_consistent_gap_controls"]
    return dict(totals)


def load_sealed(cohort, expected_hash):
    path = GENERATED / f"{cohort}_seal.json"
    assert sha256(path.read_bytes()).hexdigest() == expected_hash
    seal = read_json(path)
    public = read_json(GENERATED / f"{cohort}_public.json")
    assert seal["public_sha256"] == digest(public)
    return public, seal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_sha256")
    parser.add_argument("--cohort", default="main")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed(args.cohort, args.seal_sha256)
    tiny = reduced_order(start + min(30, AUDIT_CPU))
    full = sealed_audit(public, seal, start + AUDIT_CPU)
    summary = {"seal_sha256": args.seal_sha256, "tiny": tiny, "full": full,
               "cpu_seconds": process_time() - start}
    write_json(RESULTS / f"{args.cohort}_audit.json", summary)
    print(summary)


if __name__ == "__main__":
    main()
