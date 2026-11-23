"""Compare literal keys, split prefix classes, and exhaustive lazy replay."""

from collections import Counter
from dataclasses import replace
from itertools import combinations
from random import Random
from time import process_time

from pysat.solvers import Cadical300

from cl1466_engine import LayoutCase
from ds1484_checks import banks, signature
from fm1577_common import encrypt
from fm1577_encoding import opening_root
from ft1578_runtime import awake, read
from pc1675_classes import add_classes, priority
from pc1675_lazy import lazy_keys
from pc1675_profile import OUT, ROOT, checkpoint, selected_observations
from sp1665_checks import enumerate_sat, literal, packet
from sp1665_search import Partition, extract, model_values, prefix_case, stock

SEED = 1675007
FREEZE = ROOT / "results/split43_1665_20261123/FREEZE.json"


def backwards_class(case, q, rows):
    """An independent oracle traces back every read to its reset origin."""
    live = [set() for _ in rows]
    for body, line in zip(case.crib, case.ciphertext, strict=True):
        for t, x in enumerate(body):
            slot = case.readers[x]
            for earlier in reversed(body[:t]):
                live[earlier].add(slot)
                slot = (rows[earlier][slot] + 1) % case.n
            assert q[slot] == line[t]
    return tuple(q), tuple(tuple((i, row[i]) for i in sorted(seen))
                        for row, seen in zip(rows, live, strict=True))


def fixtures():
    rng = Random(SEED)
    for index in range(8):
        n, a = ((5, 2), (6, 2), (7, 3))[index % 3]
        readers = [n * x // a for x in range(a)]
        q = rng.sample(range(n), n)
        choices = banks(n, tuple(readers))
        moves = [list(rng.choice(options)) for options in choices]
        width = (0, 3, 4)[index % 3]
        moves[1] = list(rng.choice([row for row in choices[1]
                                   if sum(i != j for i, j in enumerate(row)) == width]))
        bodies = [[1, 0] + [rng.randrange(a) for _ in range(4)],
                  [1, 1] + [rng.randrange(a) for _ in range(4)]]
        cuts = (1 + index % 4, 1 + index // 2)
        names = {site: q[site] for site in rng.sample(range(n), n - 3)}
        supplied_moves = {0: moves[0]}
        if a == 3 and index == 2:
            supplied_moves[2] = moves[2]
        crib = [body[:cut] + [None]*(len(body)-cut) for body, cut in zip(bodies, cuts, strict=True)]
        yield LayoutCase(n, a, names, supplied_moves, encrypt(bodies, q, moves, readers),
                         crib, "-", "-", readers)


def impossible_shuffle(case, crop, guard):
    for b, body in enumerate(case.ciphertext):
        for i, j in combinations(range(len(crop.crib[b]), len(body)), 2):
            guard()
            if body[i] == body[j]:
                continue
            changed = body[:]
            changed[i], changed[j] = changed[j], changed[i]
            if any(a == b for a, b in zip(changed, changed[1:])):
                continue
            shuffle = replace(case, ciphertext=case.ciphertext[:b] + [changed] + case.ciphertext[b+1:])
            result, _ = literal(shuffle, crop)
            if result and not any(t is not None for t in result.values()):
                return shuffle, (b, i, j)
    return None, None


def row_order(sig):
    return tuple(priority(site, old) for row in sig[1] for site, old in enumerate(row))


def check(full, policy, guard):
    crop = prefix_case(full)
    root = opening_root(crop, "L1249")
    expected, checked = literal(full, crop)
    raw = enumerate_sat(full, crop, root)
    assert raw == expected, "stock prefix solutions disagree with literal enumeration"
    expected_full = {sig: text for sig, text in expected.items() if text is not None}
    prefixes = {}
    for sig in expected:
        tag = backwards_class(crop, *sig)
        assert selected_observations(crop, *sig) == tuple(sum(1 << site for site, _ in row) for row in tag[1])
        if tag not in prefixes or row_order(sig) < row_order(prefixes[tag]):
            prefixes[tag] = sig

    observed, actual_full = set(), {}
    counters = Counter()
    with Cadical300() as solver:
        pool, types = stock(solver, crop, root)
        added = add_classes(pool, root, guard)
        split = Partition(solver, pool, types, policy, guard)
        split.partition()
        values = model_values(solver)

        def accept(_piece):
            key, pushes, _ = extract(pool, packet(full), values)
            sig = signature(key["q"], key["T"])
            class_id = backwards_class(crop, *sig)
            assert class_id not in observed and prefixes[class_id] == sig, "noncanonical class"
            observed.add(class_id)
            for witness in lazy_keys(full, crop, root, key, guard, counters, expand=True):
                final_sig = signature(witness["q"], witness["T"])
                text = tuple(map(tuple, witness["plaintext"]))
                assert final_sig not in actual_full
                assert backwards_class(crop, *final_sig) == class_id
                assert encrypt(text, witness["q"], witness["T"], full.readers) == full.ciphertext
                actual_full[final_sig] = text
            pool.block(key, pushes)
            return False

        while split.queue:
            guard()
            assert not split.visit(accept)
        stats = split.snapshot()
        assert stats["root_open"] == stats["leaf_open"] == 0

    assert observed == set(prefixes), "a legal prefix class disappeared"
    assert actual_full == expected_full, "lazy replay lost or added a full key"
    assert set(actual_full.values()) == set(expected_full.values())
    return dict(cards=full.n, supplied=sum(map(len, crop.crib)), literal_candidates=checked,
                prefix_keys=len(expected), prefix_classes=len(prefixes), replayable_keys=len(expected_full),
                distinct_texts=len(set(expected_full.values())), split=stats, lazy=dict(counters),
                encoding_types=Counter(row["kind"] for row in added))


def main():
    start, cpu = awake(), process_time()
    deadline = read(OUT / "START.json")["awake_clock"] + 14400 - 300
    checkpoint("STAGE1_START", status="RUNNING", deadline_awake=deadline, seed=SEED)

    def guard():
        if awake() >= deadline:
            raise TimeoutError("Hard awake limit reached in soundness check")

    policy = read(FREEZE)["split"]
    results = []
    shuffles = 0
    for index, case in enumerate(fixtures()):
        guard()
        row = check(case, policy, guard)
        assert row["replayable_keys"]
        results.append(dict(case=index, kind="plant", **row))
        print(index, row["prefix_keys"], row["prefix_classes"], row["replayable_keys"], flush=True)
        if shuffles < 2:
            null, swap = impossible_shuffle(case, prefix_case(case), guard)
            if null is not None:
                row = check(null, policy, guard)
                assert row["prefix_classes"] and not row["replayable_keys"]
                results.append(dict(case=index, kind="impossible_shuffle", swap=swap, **row))
                shuffles += 1
                print(index, "shuffle", row["prefix_keys"], row["prefix_classes"], flush=True)
    assert shuffles == 2 and any(r["distinct_texts"] > 1 for r in results)
    sums = {k: sum(r[k] for r in results) for k in
            ("literal_candidates", "prefix_keys", "prefix_classes", "replayable_keys", "distinct_texts")}
    assert sums["prefix_keys"] > sums["prefix_classes"]
    checkpoint("STAGE1", status="PASS", seed=SEED, plants=8, impossible_shuffles=2,
               totals=sums, cases=results, cpu_seconds=process_time()-cpu, stage_seconds=awake()-start)


if __name__ == "__main__":
    main()
