"""Launch unchanged E+P with the declared puzzle seed, or check a supplied key."""
from pathlib import Path
import sys

from sd1540_watch import SOLVER, TEXTS

sys.path.insert(0, str(SOLVER / "scripts"))
import kn25_1493_eager as engine


def search(packet, root, output, deadline, invoked, seed, trace):
    started = engine.awake()
    seed = int(seed)
    assert engine.SEED == 1409 and seed not in (1409, 1537)
    engine.SEED = seed
    trajectory = []
    trace_path = Path(output).with_suffix(".trace.json")
    clock_start = None

    class ProbeComplete(Exception):
        """The optional 60-second search-only preflight ended."""

    if int(trace):
        class TracedSolver(engine.Cadical300):
            def solve_limited(self, *args, **kwargs):
                nonlocal clock_start
                if int(trace) == 2:
                    now = engine.awake()
                    if clock_start is None:
                        clock_start = now
                        engine.write(Path(output).with_suffix(".ready.json"), dict(search_awake=now))
                    if now >= clock_start + 59.2:
                        raise ProbeComplete
                result = super().solve_limited(*args, **kwargs)
                if len(trajectory) < 1024:
                    trajectory.append(self.accum_stats())
                    count = len(trajectory)
                    if (count & (count - 1)) == 0:
                        engine.write(trace_path, trajectory)
                return result
        engine.Cadical300 = TracedSolver
    try:
        engine.solve(engine.load_case(packet), engine.read(root), Path(output),
                     float(deadline), TEXTS, started, float(invoked), "E+P")
    except ProbeComplete:
        pass
    if int(trace):
        engine.write(trace_path, trajectory)


def check(packet, root, answer, output, wrong_row=None):
    from ds1484_packets import decrypt, legal_row
    from kn25_1493_checks import assumptions, check_key
    from sc1409_sat import FALSE

    case, root, key = engine.load_case(packet), engine.read(root), engine.read(answer)
    with engine.Cadical300() as solver:
        solver.configure({"seed": engine.SEED})
        model = engine.build(solver, case, root, "E+P")
        check_key(model, solver, key, "eager")
        result = dict(supplied_key="SAT", exact_messages=9, cnf=model.formula.counts())
        if wrong_row:
            wrong = engine.read(wrong_row)
            letter, row = wrong["letter"], wrong["row"]
            assert legal_row(row, letter, case.readers, case.n) and row != key["T"][letter]
            moves = key["T"].copy()
            moves[letter] = row
            prefix = [body[:body.index(None)] for body in case.crib]
            cipher = [body[:len(names)] for body, names in zip(case.ciphertext, prefix, strict=True)]
            assert decrypt(cipher, key["q"], moves, case.readers, prefix) == prefix
            givens = assumptions(model, dict(q=key["q"], T=moves))
            assert FALSE not in givens and solver.solve(assumptions=givens) is False
            result["wrong_row"] = dict(status="UNSAT", letter=letter, row=row,
                                       preserves_known_reads=True, remaining_key_pinned=True)
    engine.write(output, result)


if __name__ == "__main__":
    if sys.argv[1] == "seed":
        search(*sys.argv[2:])
    else:
        assert sys.argv[1] == "check"
        check(*sys.argv[2:])
