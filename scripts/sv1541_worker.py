"""Run the byte-pinned E+P puzzle engine with a single search-order adapter."""
from contextlib import contextmanager
import os
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SOLVER = Path(os.environ.get("SV1541_FROZEN_ENGINE_DIR", ROOT / "generated/sd1540/solver/scripts"))
sys.path.insert(0, str(SOLVER))
import kn25_1493_eager as engine

from ds1484_packets import decrypt, encrypt, legal_row, replay
from sc1409_replay_io import Case, read, text_hash, write
from sc1409_sat import FALSE
from sv1541_diversifier import LogicalFixed, LogicalModel, SearchOrder


class ProbeComplete(Exception):
    """Stop once call 16 returns and its counters are saved."""


@contextmanager
def adapted(mode, variant, after_call=None):
    build = engine.build

    def build_and_load(solver, *args):
        model = build(solver, *args)
        solver.finalize(model.formula.variables)
        return model

    with (patch.object(engine, "Cadical300", lambda: SearchOrder(mode, variant, after_call)),
          patch.object(engine, "build", build_and_load),
          patch.object(engine, "FixedValues", LogicalFixed),
          patch.object(engine, "ProjectedModel", LogicalModel)):
        yield


def search(mode, variant, packet, root, output, deadline, invoked, calls):
    started = engine.awake()
    invoked = float(invoked)
    output = Path(output)
    phase_path = output.with_suffix(".phases.json")
    trace_path = output.with_suffix(".trace.json")
    count = int(calls)
    trace = []
    call = 0
    sample_at = (60, 300, 600)
    next_sample = 0

    def after_call(solver, result):
        nonlocal call, next_sample
        call += 1
        if call == 1:
            write(phase_path, solver.phase_receipt())
        if not count:
            elapsed = engine.awake() - invoked
            if call in (1, 16) or (next_sample < len(sample_at) and elapsed >= sample_at[next_sample]):
                trace.append(dict(call=call, seconds=elapsed, counters=solver.accum_stats()))
                write(trace_path, trace)
                while next_sample < len(sample_at) and elapsed >= sample_at[next_sample]:
                    next_sample += 1
            return
        trace.append(solver.accum_stats())
        write(trace_path, trace)
        assert result is None, "Counter-only preflight unexpectedly reached a final answer"
        if len(trace) == count:
            raise ProbeComplete

    with adapted(mode, int(variant), after_call):
        try:
            engine.solve(engine.load_case(packet), read(root), output, float(deadline),
                         400, started, invoked, "E+P")
        except ProbeComplete:
            pass


def check(mode, variant, packet, root, answer, output, wrong_row=None):
    from kn25_1493_checks import assumptions

    case, root, key = engine.load_case(packet), read(root), read(answer)
    with adapted(mode, int(variant)), engine.Cadical300() as solver:
        solver.configure({"seed": engine.SEED})
        model = engine.build(solver, case, root, "E+P")
        solver.set_phases(model.formula.phases)
        replay(case.packet(), key)
        given = assumptions(model, key)
        assert FALSE not in given and solver.solve(assumptions=given)
        found, _ = engine.decode(model, LogicalModel(LogicalFixed(solver)))
        assert found == key
        result = dict(supplied_key="SAT", exact_messages=9, cnf=model.formula.counts())
        if wrong_row:
            wrong = read(wrong_row)
            letter, row = wrong["letter"], wrong["row"]
            assert legal_row(row, letter, case.readers, case.n) and row != key["T"][letter]
            moves = key["T"].copy()
            moves[letter] = row
            prefix = [body[:body.index(None)] for body in case.crib]
            cipher = [body[:len(names)] for body, names in zip(case.ciphertext, prefix, strict=True)]
            assert decrypt(cipher, key["q"], moves, case.readers, prefix) == prefix
            given = assumptions(model, dict(q=key["q"], T=moves))
            assert FALSE not in given and solver.solve(assumptions=given) is False
            result["wrong_row"] = dict(status="UNSAT", letter=letter, row=row,
                                       preserves_known_reads=True, remaining_key_pinned=True)
    write(output, result)


def toys(mode, variant, output):
    from cl1466_checks import toy_root
    from ds1484_checks import banks, brute, signature

    with SearchOrder(mode, int(variant)) as solver:
        solver.configure({"seed": engine.SEED})
        for clause in ([1], [2], [-3], [4, 5]):
            solver.add_clause(clause)
        solver.finalize(5)
        assert solver.propagate()[0]
        fixed = LogicalFixed(solver)
        assert [fixed(lit) for lit in (2, -2, 3, -3, 4, 5)] == [1, -1, -1, 1, 0, 0]
    rng = Random(1493_000_000)
    results = []
    n = 7
    for trial in range(10):
        a = 2 if trial % 2 == 0 else 3
        readers = [n * x // a for x in range(a)]
        sites = list(range(n))
        move_rows = [list(rng.choice(bank)) for bank in banks(n, tuple(readers))]
        fixed = {0: sites} if a == 2 else {0: sites, 1: move_rows[1]}
        q = rng.sample(sites, n)
        names = {site: q[site] for site in rng.sample(sites, 3 + trial % 2)}
        sizes = (5, 10) if trial < 6 else (10, 15)
        text = [[rng.randrange(a) for _ in range(size)] for size in sizes]
        crib = [line[:len(line)*2//5] + [None] * (len(line) - len(line)*2//5) for line in text]
        case = Case(n, a, names, fixed, encrypt(text, q, move_rows, readers), crib, "-", "-")
        root = toy_root(case)
        expected = brute(case)
        assert signature(q, move_rows) in expected
        with adapted(mode, int(variant)), engine.Cadical300() as solver:
            solver.configure({"seed": engine.SEED})
            model = engine.build(solver, case, root, "E+P")
            solver.set_phases(model.formula.phases)
            actual = {}
            while solver.solve():
                values = set(solver.get_model())
                key, pushes = engine.decode(model, LogicalModel(LogicalFixed(solver)))
                assert key == engine.decode(model, values)[0]
                sig = signature(key["q"], key["T"])
                assert sig not in actual
                actual[sig] = tuple(map(tuple, key["plaintext"]))
                model.block(key, pushes)
            assert actual == expected, (trial, mode, variant)
            phases = solver.phase_receipt()
        results.append(dict(trial=trial, keys=len(expected),
                            texts=len({text_hash(value) for value in expected.values()}),
                            cnf=model.formula.counts(), phases=phases))
    assert any(row["texts"] > 1 for row in results)
    assert any(row["phases"]["count"] > 0 for row in results)
    write(output, dict(mode=mode, variant=int(variant), cases=results))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    {"search": search, "check": check, "toys": toys}[action](*args)
