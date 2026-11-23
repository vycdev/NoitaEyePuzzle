"""Literal complete-key comparisons for both move-row partitions."""
from collections import Counter
import ctypes
from itertools import permutations, product
from pathlib import Path
from random import Random
import sys

from fc1684_census import FOUND, PROGRESS, Mirror
from fc1684_common import WORK, awake, write
from fc1684_search import PAIR, native_stream
from fc1684_worker import frequency, row_arms, stock_pool

from br1619_prefix import independent_positions
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from fm1577_common import draw_row, encrypt, replay
from fm1577_encoding import assumptions, witness
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues


def signature(key):
    return tuple(key["q"]), *map(tuple, key["T"])


def examples(n):
    rng = Random(168402 + n)
    q = rng.sample(range(n), n)
    sites = [0, n // 2]
    rows = [draw_row(rng, n, "W4") for _ in sites]
    text = [[start] + [rng.randrange(2) for _ in range(17)] for start in (0, 1, 0, 1)]
    cipher = encrypt(text, q, rows, sites)
    visible = sorted(rng.sample(range(n), n - 2))
    plant = dict(n=n, a=2, sites=sites, crib=text, ciphertext=cipher,
                 names=[[i, q[i]] for i in visible], moves=[], lm="", source_model="")
    impossible = plant | {"ciphertext": [line[:] for line in cipher]}
    # Keep lengths and glyph counts but contradict the common reset by swapping
    # the first glyph on just one of the two bodies that start with that letter.
    line = impossible["ciphertext"][2]
    index = next(i for i, x in enumerate(line) if x != line[0])
    line[0], line[index] = line[index], line[0]
    return plant, impossible, dict(q=q, T=rows, plaintext=text, sites=sites)


def literal(packet, stop):
    n, sites = packet["n"], packet["sites"]
    universe = list(permutations(range(n)))
    rows = [row for row in universe if sum(i != old for i, old in enumerate(row)) <= 4]
    resets = [q for q in universe if all(q[i] == x for i, x in packet["names"])]
    pulls = {row: tuple((x + 1) % n for x in row) for row in rows}
    paths = [list(zip(text, cipher, strict=True))
             for text, cipher in zip(packet["crib"], packet["ciphertext"], strict=True)]
    legal = set()

    def matches(q, moves):
        for body in paths:
            deck = q
            for x, emitted in body:
                if deck[sites[x]] != emitted:
                    return False
                deck = tuple(deck[i] for i in moves[x])
        return True

    for q, first, second in product(resets, rows, rows):
        if matches(q, (pulls[first], pulls[second])):
            legal.add((q, first, second))
    assert awake() < stop
    return legal, len(resets) * len(rows)**2


def cubed(packet, requested_depth, legal):
    letters = [x for x, _ in frequency(packet)][:requested_depth]
    with CheckedCadical() as solver:
        pool = stock_pool(solver, packet)
        if pool.names is None:
            assert not legal and not solver.solve()
            return dict(arms=0, keys=0, zero_key_arms=0)
        probe = lambda assumptions: solver.propagate(assumptions=list(assumptions))
        arms = [((), ())]
        for letter in letters:
            arms = [(rows + (row,), cube + own)
                    for rows, cube in arms
                    for row, own, _ in row_arms(solver, pool, letter, cube, probe)]
        partitions = {rows for rows, _ in arms}
        assert len(partitions) == len(arms)
        for key in legal:
            assert tuple(key[1 + x] for x in letters) in partitions

        counts = Counter()
        seen = set()
        values = ProjectedModel(FixedValues(solver))
        for rows, cube in arms:
            while solver.solve(assumptions=list(cube)):
                key, _ = witness(pool, values)
                sig = signature(key)
                assert all(sig[letter + 1] == row for letter, row in zip(letters, rows, strict=True))
                assert sig in legal and sig not in seen
                assert replay(packet, key, "W4") == len(packet["crib"])
                seen.add(sig)
                counts[rows] += 1
                chosen = assumptions(pool, key["q"], key["T"])
                assert FALSE not in chosen
                pool.formula.add(*(-lit for lit in chosen if lit != TRUE))
        assert seen == legal
        return dict(arms=len(arms), keys=len(seen), zero_key_arms=len(arms)-len(counts))


def native_partition(packet, stop):
    n = packet["n"]
    letters = [x for x, _ in frequency(packet)]
    cnf = WORK / "tmp/tiny-check.cnf.bin"
    try:
        with cnf.open("xb") as encoded, Mirror(encoded) as solver:
            pool = stock_pool(solver, packet)
            solver.flush()
            encoded.flush()
            if pool.names is None:
                assert not solver.propagate()[0]
                return dict(one=0, two=0)
            probe = lambda cube: solver.propagate(assumptions=list(cube))
            one = list(row_arms(solver, pool, letters[0], (), probe))
            expected = {(row, second): gain for row, cube, _ in one
                        for second, _, gain in row_arms(solver, pool, letters[1], cube, probe)}
            old_count = {row: gain for row, _, gain in one}
            one_rows, two_rows = [], []
            mtx = (ctypes.c_int * (2 * n * n))(*[
                pool.moves[x].inverse[i].get((old+1) % n, FALSE)
                for x in letters for i in range(n) for old in range(n)])

            @FOUND
            def first(row, gain):
                one_rows.append((tuple(row[:n]), gain))

            @PROGRESS
            def progress(*_):
                pass

            @PAIR
            def pair(row, second, gain, rank):
                two_rows.append(((tuple(row[:n]), tuple(second[:n])), gain, rank))
                return False

            totals = (ctypes.c_uint64 * 8)()
            native_stream()(n, mtx, max(.1, stop-awake()-1), first, progress, pair,
                            pool.formula.variables, bytes(cnf), totals)
            assert totals[2] == 0 and totals[3] == 1
            assert dict(one_rows) == old_count and len(one_rows) == len(old_count)
            assert {rows: gain for rows, gain, _ in two_rows} == expected
            assert len(two_rows) == len(expected)
            assert [rank for _, _, rank in two_rows] == list(range(1, len(two_rows)+1))
            return dict(one=len(one_rows), two=len(two_rows))
    finally:
        cnf.unlink(missing_ok=True)


def checks(output, stop):
    results = []
    for n in range(5, 9):
        plant, impossible, truth = examples(n)
        assert replay(plant, truth, "W4") == len(plant["crib"])
        independently = independent_positions(plant, truth)
        with CheckedCadical() as solver:
            pool = stock_pool(solver, plant)
            pins = assumptions(pool, truth["q"], truth["T"])
            assert FALSE not in pins
            assert solver.solve(assumptions=[lit for lit in pins if lit != TRUE])
            key, _ = witness(pool, ProjectedModel(FixedValues(solver)))
            assert signature(key) == signature(truth)
            assert key["plaintext"] == truth["plaintext"]
        for name, packet in (("plant", plant), ("impossible_shuffle", impossible)):
            legal, tested = literal(packet, stop)
            assert (signature(truth) in legal) if name == "plant" else (not legal)
            depth_checks = {str(depth): cubed(packet, depth, legal) for depth in (1, 2)}
            native = native_partition(packet, stop)
            assert native["one"] == depth_checks["1"]["arms"]
            assert native["two"] == depth_checks["2"]["arms"]
            results.append(dict(cards=n, role=name, literal_keys_tested=tested, legal_keys=len(legal),
                                known_key_round_trip=independently if name == "plant" else None,
                                depth_checks=depth_checks, native=native))
            write(output, dict(status="RUNNING", cases=results))
    write(output, dict(status="PASS", cases=results))


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop = sys.argv[1:]
    checks(Path(output), float(stop))
