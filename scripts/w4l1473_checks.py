"""Independent finite controls for all three channelled puzzle laws."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
from random import Random
from types import SimpleNamespace
from unittest.mock import patch
import os
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula, peak_rss
from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from cn1420_run import resident
from nm1399_run import encrypt
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import TRUE, Permutation, awake
import sc1409_sat
from w4c1471_checks import bank, brute, key_id, legal_catalogue
from w4c1471_engine import W4Pool, canonical_swaps, support_bound
from w4c1471_grade import w4_physical
from w4l1473_engine import ChannelledPool, ladder_layout, channel_types, narrow_key_variables
from w4l1473_moves import RUNGS, TYPE_NAMES, move_type


def selected_type(move, model):
    active = [i for i, lit in enumerate(move.types) if lit == TRUE or lit in model]
    assert len(active) == 1
    return active[0]


def validate_channels(move, values, row):
    assert selected_type(move, values) == move_type(row)
    for old, arcs in enumerate(move.arcs):
        actual, = [new for new, lit in arcs.items() if lit == TRUE or lit in values]
        assert row[actual] == old


def sat_rows(n, rung):
    full = [(1 << n) - 1] * n
    with Cadical300() as solver:
        formula = MeteredFormula(solver)
        if rung == "A":
            _, (move,) = narrow_key_variables(formula, SimpleNamespace(n=n, a=1), full * 2)
            endpoints = None
        else:
            move = Permutation(formula, full)
            move.moved = support_bound(formula, move, n)
            pool = object.__new__(ChannelledPool)
            pool.n, pool.formula, pool.depth = n, formula, 2 if rung == "B" else 3
            endpoints = pool.factor_unknown(move)
            channel_types(formula, move, n, endpoints, rung)
        found = set()
        while solver.solve():
            values = set(solver.get_model())
            row = tuple((old - 1) % n for old in move.selected(values, inverse=True))
            assert row not in found
            validate_channels(move, values, row)
            found.add(row)
            if endpoints:
                choices = [(i, lit) for endpoint in endpoints for i, lit in endpoint.guards.items()
                           if lit in values]
                assert [i for i, _ in choices] == [
                    i for pair in canonical_swaps(row)[:pool.depth] for i in pair]
                solver.add_clause([-lit for _, lit in choices])
            else:
                solver.add_clause([-move.arcs[old][new] for new, old in enumerate(row)])
        return found, formula.counts()


def catalogue(output):
    n = 7
    library = legal_catalogue(n)
    out = {}
    for rung, types in RUNGS.items():
        expected = {row for row in library if move_type(row) in types}
        observed, formula_counts = sat_rows(n, rung)
        assert observed == expected, rung
        counts = Counter(move_type(row) for row in expected)
        out[rung] = dict(rows=len(expected), types={TYPE_NAMES[t]: counts[t] for t in types},
                         membership_equal=True, counts=formula_counts)
    write(output, dict(status="PASS", n=n, rungs=out))


def exhaust(case, channelled):
    with Cadical300() as solver:
        formula = MeteredFormula(solver)
        pool = (ChannelledPool(formula, case, toy_root(case), "C") if channelled
                else W4Pool(formula, case, toy_root(case)))
        pool.prepare("A")
        out = {}
        while solver.solve():
            values = set(solver.get_model())
            key, pushes = pool.candidate(values)
            text, failures = pool.trace(key, pushes, values)
            assert not failures
            w4_physical(case.packet(), key, text, case.names, case.moves)
            if channelled:
                for move, row in zip(pool.moves, key["T"], strict=True):
                    validate_channels(move, values, row)
            signature = key_id(key)
            assert signature not in out
            out[signature] = tuple(map(tuple, text))
            pool.block(key, pushes)
        return out


def toys(output, seed=1471007, count=24):
    rng = Random(seed)
    n, rows = 7, legal_catalogue(7)
    results, shapes = [], set()
    for trial in range(count):
        a = 3
        readers = [0, *sorted(rng.sample(range(1, n - 1), a - 1))]
        banks = [bank(n, readers, x, rows) for x in range(a)]
        q = rng.sample(range(n), n)
        planted = [list(range(n)), *(list(rng.choice(banks[x])) for x in range(1, a))]
        sizes = [rng.randrange(7, 14) for _ in range(trial % 2 + 1)]
        messages = [[rng.randrange(a) for _ in range(size)] for size in sizes]
        both_unknown = trial % 6 == 0
        given = {0: planted[0]} if both_unknown else {0: planted[0], 2: planted[2]}
        names = dict(enumerate(q if both_unknown else q[:3]))
        case = LayoutCase(n, a, names, given, [], [], "", "", readers)
        case.ciphertext = encrypt(case.packet(), q, planted, messages)
        case.crib = [[x if i in {0, 1, len(body) // 2} else None for i, x in enumerate(body)]
                     for body in messages]
        expected, trials = brute(case, banks)
        assert key_id(dict(q=q, T=planted)) in expected
        assert exhaust(case, False) == expected == exhaust(case, True), trial
        shapes.update(move_type(row) for (_, key_rows) in expected for row in key_rows)
        results.append(dict(trial=trial, keys=len(expected), trials=trials,
                            texts=len(set(expected.values())), both_rows_unknown=both_unknown))
    assert shapes == set(range(5))
    write(output, dict(status="PASS", seed=seed, toys=len(results), cases=results,
                       keys=sum(r["keys"] for r in results), texts=sum(r["texts"] for r in results),
                       three_way_equality=True))


def probe(mode, rung, packet, data, output):
    case = load_case(packet)
    start = awake()
    if mode == "rows":
        key = read(data)
        case = replace(case, moves=dict(enumerate(key["T"])))
        root = toy_root(case)
    else:
        root = read(data)
    pool, args, options, _, _ = ladder_layout(rung, "adaptive", case, root)
    with Cadical300() as solver:
        solver.configure({"seed": sc1409_sat.SEED, **options})
        formula = MeteredFormula(solver)
        if rung == "A":
            with patch.object(sc1409_sat, "key_variables", narrow_key_variables):
                model = pool(formula, case, root, *args)
        else:
            model = pool(formula, case, root, *args)
        model.prepare("A" if mode == "rows" else "B")
        record = dict(status="PASS", known=sum(x is not None for line in case.crib for x in line),
                      rss_bytes=resident(os.getpid()), peak_rss_bytes=peak_rss(),
                      load_seconds=awake() - start, counts=formula.counts(),
                      families=formula.family_counts(), topology=dict(model.topology))
        if mode == "rows":
            assert solver.solve()
            values = set(solver.get_model())
            actual, pushes = model.candidate(values)
            text, failures = model.trace(actual, pushes, values)
            assert not failures and text == key["plaintext"] and actual["T"] == key["T"]
            assert len(text) == 9 and sum(map(len, text)) == 1027
            w4_physical(case.packet(), actual, text, case.names, case.moves)
            for move, row in zip(model.moves, actual["T"], strict=True):
                validate_channels(move, values, row)
            record.update(text_sha256=text_hash(text), characters=1027, messages=9, names_supplied=False)
    write(Path(output), record)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "catalogue":
        catalogue(*args)
    elif mode == "toys":
        toys(*args)
    else:
        probe(mode, *args)
