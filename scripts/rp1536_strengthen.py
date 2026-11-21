"""Bound one unchanged E+P SAT call for each single-row Noita practice candidate."""
from collections import Counter
from ctypes import CDLL, c_double, c_void_p
from itertools import count, zip_longest
from pathlib import Path
import sys

from pysat.solvers import Cadical300

from cg1426_pool import ProjectedModel, peak_rss
from mc1533_assume import eager, literals
from rp1536_common import WORK, awake, read, write
from rp1536_probe import build
from sc1409_replay_io import parse, text_hash


class RowDeadline:
    """Install a native solver callback without a separate thread."""
    def __init__(self, solver):
        fixed = eager.FixedValues(solver)
        self.pointer = fixed.pointer
        self.connect = fixed.library._ZN10CaDiCaL3006Solver18connect_terminatorEPNS_10TerminatorE
        self.disconnect = fixed.library._ZN10CaDiCaL3006Solver21disconnect_terminatorEv
        self.connect.argtypes, self.connect.restype = [c_void_p, c_void_p], None
        self.disconnect.argtypes, self.disconnect.restype = [c_void_p], None
        self.library = CDLL(str(WORK / "tmp/row-clock.dylib"))
        self.library.rp1536_new_clock.restype = c_void_p
        self.library.rp1536_free_clock.argtypes = [c_void_p]
        self.library.rp1536_free_clock.restype = None
        self.library.rp1536_set_clock.argtypes = [c_void_p, c_double]
        self.library.rp1536_set_clock.restype = None

    def __enter__(self):
        self.clock = self.library.rp1536_new_clock()
        self.connect(self.pointer, self.clock)
        return self

    def __exit__(self, *_):
        self.disconnect(self.pointer)
        self.library.rp1536_free_clock(self.clock)

    def set(self, deadline):
        self.library.rp1536_set_clock(self.clock, deadline)


def candidates(census):
    letters = [str(x) for x in census["letters"]]
    by_letter = [list(enumerate(census["rows"][x]["rows"])) for x in letters]
    ordinal = count()
    for round_rows in zip_longest(*by_letter):
        for letter, item in zip(letters, round_rows, strict=True):
            if item is not None:
                index, row = item
                yield next(ordinal), letter, index, row


def qualify():
    with Cadical300() as solver:
        # A guarded finite pigeonhole formula tests termination and a second
        # easy call to the same incremental instance after termination.
        n = 10
        guard = 1
        for p in range(n + 1):
            solver.add_clause([-guard, *range(2 + p*n, 2 + (p+1)*n)])
        for hole in range(n):
            for p in range(n + 1):
                for q in range(p):
                    solver.add_clause([-guard, -(2 + p*n + hole), -(2 + q*n + hole)])
        with RowDeadline(solver) as timer:
            t0 = awake()
            timer.set(t0 + .01)
            assert solver.solve_limited(assumptions=[guard]) is None
            first = awake() - t0
            timer.set(awake() + 1)
            assert solver.solve_limited(assumptions=[-guard]) is True
        return dict(status="PASS", timeout_seconds=first, reusable=True)


def strengthen(dest, packet, root_path, census_path, lane, stop, invoked):
    census = read(census_path)
    case, root = parse(packet), read(root_path)
    statistics = {str(x): Counter() for x in census["letters"]}
    rejected = {x: [] for x in statistics}
    certificates = []
    longest = attempted = late = 0
    exhausted = False

    def snapshot():
        write(dest, dict(status="COMPLETE" if exhausted else "CAPPED", lane=lane,
                         calls=attempted, counts=statistics, unsat_indices=rejected,
                         longest_call_seconds=longest, late_calls=late,
                         certificates=certificates, solver_startup_seconds=0, replay_rejections=0))

    with Cadical300() as solver:
        encoding = build(solver, case, root)
        model = ProjectedModel(eager.FixedValues(solver))
        with RowDeadline(solver) as timer:
            snapshot()
            last = awake()
            for ordinal, letter, index, row in candidates(census):
                if ordinal % 2 != lane:
                    continue
                if awake() + 3 >= stop:
                    break
                pins = literals(encoding, [(int(letter), row)])
                assert -1 not in pins
                began = awake()
                timer.set(began + 2.8)
                result = solver.solve_limited(assumptions=pins)
                elapsed = awake() - began
                longest = max(longest, elapsed)
                late += elapsed > 3
                attempted += 1
                if result is None or elapsed > 3:
                    statistics[letter]["UNKNOWN"] += 1
                elif result is False:
                    statistics[letter]["UNSAT"] += 1
                    rejected[letter].append(index)
                else:
                    statistics[letter]["SAT"] += 1
                    key, _ = eager.decode(encoding, model)
                    assert key["T"][int(letter)] == row
                    certificates.append(dict(witness=key, seconds=awake() - invoked,
                                             peak_rss_bytes=peak_rss(), text_sha256=text_hash(key["plaintext"]),
                                             letter=int(letter), row_index=index, ordinal=ordinal))
                if awake() - last >= 8 or result is not None and elapsed <= 3:
                    snapshot()
                    last = awake()
            else:
                exhausted = True
    snapshot()


if __name__ == "__main__":
    mode, dest, *args = sys.argv[1:]
    if mode == "qualify":
        write(Path(dest), qualify())
    else:
        packet, root, census, lane, stop, invoked = args
        strengthen(Path(dest), packet, root, census, int(lane), float(stop), float(invoked))
