"""Check archived replay and compare the split with exhaustive tiny puzzle walks."""

import argparse
from itertools import permutations, product
from random import Random

from pysat.solvers import Cadical300

from cl1466_engine import LayoutCase, load_case
from ds1484_checks import banks, signature
from fm1577_common import awake, encrypt, legal
from fm1577_encoding import assumptions, opening_root
from nj1606_common import replay
from sc1409_replay_sat import FALSE
from sp1665_search import Partition, extract, model_values, prefix_case, stock
from ft1578_runtime import read, write


def keyed(packet, root, answer):
    data, truth = read(packet), read(answer)
    physical = replay(data, truth, "L1249")
    case = prefix_case(load_case(packet))
    with Cadical300() as solver:
        pool, types = stock(solver, case, read(root))
        given = assumptions(pool, truth["q"], truth["T"])
        assert FALSE not in given and solver.solve(assumptions=given)
        values = model_values(solver)
        key, _, text = extract(pool, data, values)
        assert key == {name: truth[name] for name in key} and text == truth["plaintext"]
        for x, choices in types.items():
            selected = [width for width, arm in zip((0, 3, 4), choices, strict=True)
                        if all(lit in values for lit in arm)]
            assert selected == [sum(i != j for i, j in enumerate(truth["T"][x]))]

        fallback = None
        for x, row in enumerate(truth["T"]):
            choices = [list(range(case.n)), [row.index(i) for i in range(case.n)]]
            for changed in choices:
                if changed == row or not legal(changed, x, case.readers, "L1249", case.n):
                    continue
                rows = truth["T"].copy()
                rows[x] = changed
                cipher = encrypt(truth["plaintext"], truth["q"], rows, case.readers)
                if not any(body[:len(known)] != before for body, before, known in
                           zip(cipher, case.ciphertext, case.crib, strict=True)):
                    continue
                bad = assumptions(pool, truth["q"], rows)
                mutation = dict(letter=x, row=changed, all_arcs_in_domain=FALSE not in bad,
                                differing_messages=sum(b != a for b, a in zip(cipher, data["ciphertext"], strict=True)))
                fallback = (mutation, bad)
                if mutation["all_arcs_in_domain"]:
                    break
            if fallback and fallback[0]["all_arcs_in_domain"]:
                break
        assert fallback is not None
        mutation, bad = fallback
        assert not solver.solve(assumptions=bad)
        return dict(status="PASS", planted_prefix_sat=True, changed_prefix_unsat=True,
                    mutation=mutation, physical=physical, cnf=pool.formula.counts(),
                    observed_type_rows=len(types), conflicts=solver.accum_stats()["conflicts"])


def literal_read(cipher, q, rows, readers, crib):
    text = []
    for line, known in zip(cipher, crib, strict=True):
        deck = list(q)
        body = []
        for card, supplied in zip(line, known, strict=True):
            site = deck.index(card)
            if site not in readers:
                return None
            x = readers.index(site)
            if supplied is not None and supplied != x:
                return None
            body.append(x)
            advanced = deck[1:] + deck[:1]
            deck = [advanced[site] for site in rows[x]]
        text.append(tuple(body))
    return tuple(text)


def literal(case, crop):
    slots = [site for site in range(case.n) if site not in case.names]
    glyphs = sorted(set(range(case.n)) - set(case.names.values()))
    possible = banks(case.n, tuple(case.readers))
    rows = [[case.moves[x]] if x in case.moves else possible[x] for x in range(case.a)]
    checked, found = 0, {}
    for unset, key_rows in product(permutations(glyphs), product(*rows)):
        names = case.names | dict(zip(slots, unset, strict=True))
        q = [names[site] for site in range(case.n)]
        checked += 1
        if literal_read(crop.ciphertext, q, key_rows, case.readers, crop.crib) is not None:
            found[signature(q, key_rows)] = literal_read(case.ciphertext, q, key_rows, case.readers, case.crib)
    return found, checked


def packet(case):
    return case.packet() | dict(sites=case.readers, names=list(case.names.items()), moves=list(case.moves.items()))


def enumerate_sat(full, crop, root, policy=None):
    data = packet(full)
    with Cadical300() as solver:
        pool, types = stock(solver, crop, root)
        values = model_values(solver)
        found = {}

        def accept(_piece):
            key, pushes, text = extract(pool, data, values)
            sig = signature(key["q"], key["T"])
            assert sig not in found
            found[sig] = tuple(map(tuple, text)) if text is not None else None
            pool.block(key, pushes)
            return False

        if policy is None:
            while solver.solve():
                accept(None)
            return found
        split = Partition(solver, pool, types, policy, lambda: None)
        split.partition()
        while split.queue:
            assert not split.visit(accept)
        summary = split.snapshot()
        assert summary["root_open"] == summary["leaf_open"] == 0
        return found, summary


def check_full_eager(case, root):
    from kn25_1493_eager import decode

    with Cadical300() as solver:
        pool, _ = stock(solver, case, root)
        values = model_values(solver)
        found = {}
        while solver.solve():
            key, pushes = decode(pool, values)
            sig = signature(key["q"], key["T"])
            assert sig not in found
            found[sig] = tuple(map(tuple, key["plaintext"]))
            pool.block(key, pushes)
    return found


def tiny(policy):
    rng = Random(1665008)
    receipts = []
    for index in range(12):
        n, a = (6, 2) if index % 2 == 0 else (7, 3)
        readers = [n * x // a for x in range(a)]
        q = rng.sample(range(n), n)
        options = banks(n, tuple(readers))
        rows = [list(rng.choice(bank)) for bank in options]
        sampled = (0, 3, 4)[index % 3]
        choices = [r for r in options[1] if sum(i != j for i, j in enumerate(r)) == sampled]
        rows[1] = list(rng.choice(choices))
        bodies = [[1] + [rng.randrange(a) for _ in range(4)],
                  [1, 0] + [rng.randrange(a) for _ in range(3)]]
        cuts = (1 + index % 3, 1 + (index // 3) % 3)
        crib = [body[:cut] + [None] * (len(body) - cut) for body, cut in zip(bodies, cuts, strict=True)]
        cipher = encrypt(bodies, q, rows, readers)
        if index in (3, 8, 11):
            # The identical supplied first letter must emit the same reset glyph.
            cipher[1][0] = (cipher[1][0] + 1) % n
        names = {site: q[site] for site in rng.sample(range(n), n - 3)}
        moves = {0: rows[0]}
        if a == 3 and index % 3:
            moves[2] = rows[2]
        full = LayoutCase(n, a, names, moves, cipher, crib, "-", "-", readers)
        crop = prefix_case(full)
        root = opening_root(crop, "L1249")
        expected, checked = literal(full, crop)
        eager = enumerate_sat(full, crop, root)
        split, stats = enumerate_sat(full, crop, root, policy)
        # A zero-visit root deliberately exercises re-splitting on easy fixtures
        # that ordinarily solve within their first conflict budget.
        resplit, forced = enumerate_sat(full, crop, root, policy | {"root_conflicts": []})
        exact_texts = {k: t for k, t in expected.items() if t is not None}
        eager_full = check_full_eager(full, root)
        assert expected == eager == split == resplit and exact_texts == eager_full
        if index not in (3, 8, 11):
            assert expected[signature(q, rows)] == tuple(map(tuple, bodies))
        receipts.append(dict(case=index, cards=n, supplied=sum(cuts), model_type=sampled,
                             literal_candidates=checked, prefix_keys=len(expected),
                             replayable_keys=len(exact_texts), distinct_texts=len(set(exact_texts.values())),
                             split=stats, forced_resplit=forced))
    assert sum(row["forced_resplit"]["resplits"] for row in receipts) > 0
    assert sum(row["forced_resplit"]["proofs"].get("propagation", 0) for row in receipts) > 0
    assert sum(row["prefix_keys"] == 0 for row in receipts) >= 3
    assert any(row["distinct_texts"] > 1 for row in receipts)
    return dict(status="PASS", seed=1665008, cases=receipts)


if __name__ == "__main__":
    import ctypes
    from pathlib import Path

    from fm1577_worker import limit_reads

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("keyed", "tiny"))
    parser.add_argument("output", type=Path)
    parser.add_argument("inputs", nargs="+", type=Path)
    args = parser.parse_args()
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([args.output, args.output.with_suffix(".json.tmp"), *args.inputs])
    begun = awake()
    result = keyed(*args.inputs) if args.action == "keyed" else tiny(read(args.inputs[0]))
    write(args.output, result | dict(check_awake_seconds=awake()-begun))
