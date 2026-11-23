"""Count disjoint complete rows using incremental UP on the stock clause stream."""
from array import array
import ctypes
from itertools import permutations
from pathlib import Path
from random import Random
import sys

from fc1684_common import WORK, awake, read, write
from fc1684_worker import frequency, row_literals, stock_pool

from cg1426_pool import peak_rss
from ck1571_transport import CheckedCadical
from sc1409_replay_sat import FALSE, TRUE
from sm1645_prefix import restrict_worker

MODULE = WORK / "cache/fc1684_up.dylib"
FOUND = ctypes.CFUNCTYPE(None, ctypes.POINTER(ctypes.c_uint8), ctypes.c_int)
PROGRESS = ctypes.CFUNCTYPE(None, ctypes.c_uint64, ctypes.c_uint64, ctypes.c_uint64)


class Mirror(CheckedCadical):
    """Forward the original clauses in order and make a compact native copy."""
    def __init__(self, stream):
        super().__init__()
        self.stream = stream
        self.buffer = array("i")

    def add_clause(self, clause, no_return=True):
        self.buffer.extend(clause)
        self.buffer.append(0)
        if len(self.buffer) >= 262144:
            self.flush()
        return super().add_clause(clause, no_return=no_return)

    def flush(self):
        self.buffer.tofile(self.stream)
        self.buffer = array("i")


def audit(solver, pool, letter, accepted, exact):
    """Compare the native trie against fresh stock queries independent of visit order."""
    n = pool.n
    rng = Random(1684000 + n)
    samples = [row for row, _ in rng.sample(list(accepted.items()), min(30, len(accepted)))]
    for size in (0, 2, 3, 4) if exact else ():
        for _ in range(35):
            support = rng.sample(range(n), size)
            moves = [p for p in permutations(support) if all(a != b for a, b in zip(p, support))]
            p = rng.choice(moves)
            row = list(range(n))
            for target, source in zip(support, p):
                row[target] = source
            samples.append(tuple(row))
    survived = 0
    for row in samples:
        all_lits = row_literals(pool, letter, row)
        ok, trail = ((False, []) if FALSE in all_lits else
                     solver.propagate(assumptions=[lit for lit in all_lits if lit != TRUE]))
        assert ok == (row in accepted), (row, ok)
        if ok:
            assert len(trail) == accepted[row], (row, len(trail), accepted[row])
        survived += ok
    return dict(compared=len(samples), survived=survived, refuted=len(samples)-survived)


def scan(output, stop, packet_path, limit, row_path, resume=None, reserve=0):
    upgraded = (WORK / "cache/fc1684_up_v2.dylib").exists()
    module = WORK / "cache/fc1684_up_v2.dylib" if upgraded else MODULE
    skip, previous = 0, 0
    if resume:
        receipt = read(resume)["sizes"]
        skip, previous = receipt["one_row"]["count"], receipt["two_rows"]["count"]
        assert upgraded and not receipt["two_rows"]["exact"]
        limit -= previous
        assert limit > 0
    cnf = WORK / "tmp" / f"{output.stem}.cnf.bin"
    restrict_worker([packet_path, output, output.with_suffix(".json.tmp"),
                     row_path, row_path.with_suffix(".json.tmp"), module, cnf])
    native = ctypes.CDLL(str(module))
    native.fc1684_count.argtypes = [
        ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.c_uint64, ctypes.c_double,
        FOUND, PROGRESS, ctypes.c_int, ctypes.c_char_p, ctypes.POINTER(ctypes.c_uint64),
    ]
    if upgraded:
        args = native.fc1684_count.argtypes
        native.fc1684_count.argtypes = ([args[0], ctypes.c_bool, args[1], args[2], ctypes.c_uint64,
                                         args[3], ctypes.c_double] + args[4:])
    native.fc1684_count.restype = None
    start = awake()
    packet = read(packet_path)
    n = packet["n"]
    letters = frequency(packet)
    accepted = {}
    result = dict(status="BUILDING", most_frequent=letters, cards=n,
                  letters=sum(map(len, packet["crib"])), sizes={})
    write(output, result)
    try:
        with cnf.open("xb") as stream, Mirror(stream) as solver:
            pool = stock_pool(solver, packet)
            solver.flush()
            stream.flush()
            counts = pool.formula.counts()
            assert stream.tell() == 4 * (counts["clauses"] + counts["literals"])
            root_sat, _ = solver.propagate()
            result.update(initial_cnf=counts, build_seconds=awake()-start, status="RUNNING")
            write(output, result)
            if not root_sat:
                result.update(status="COUNTED", sizes={name: dict(count=0, exact=True)
                                                       for name in ("one_row", "two_rows")})
                write(output, result)
                return
            entries = [entries for x, _ in letters for entries in (
                pool.moves[x].inverse[i].get((old+1) % n, FALSE)
                for i in range(n) for old in range(n))]
            mtx = (ctypes.c_int * len(entries))(*entries)
            last = start

            @FOUND
            def record(values, score):
                accepted[tuple(values[i] for i in range(n))] = score

            @PROGRESS
            def progress(one, two, branches):
                nonlocal last
                now = awake()
                if now-last > 4:
                    last = now
                    write(output, result | dict(elapsed_seconds=now-start, branches=branches,
                                                 sizes=dict(one_row=dict(count=one, exact=False),
                                                            two_rows=dict(count=previous+two, exact=False))))

            values = (ctypes.c_uint64 * 8)()
            seconds = max(.01, stop-awake()-2)
            tail = (record, progress, counts["variables"], bytes(cnf), values)
            if upgraded:
                native.fc1684_count(n, not resume, mtx, limit, skip, seconds,
                                    reserve if resume else min(reserve, 8), *tail)
            else:
                native.fc1684_count(n, mtx, limit, seconds, *tail)
            one, two, timed, two_exact, branches, static_one, static_two, root = values
            assert one == len(accepted)
            result.update(status="TIME_CAP" if timed else "COUNTED", branches=branches,
                          static_one=static_one, static_two=static_two, root_trail=root,
                          sizes=dict(one_row=dict(count=one, exact=not timed),
                                     two_rows=dict(count=previous+two, exact=bool(two_exact) and not skip)),
                          prior_two_rows=previous, skipped_first_rows=skip)
            if accepted:
                result["stock_propagation_spot_checks"] = audit(
                    solver, pool, letters[0][0], accepted, not timed)
            if not timed:
                write(row_path, [[(row,), score] for row, score in accepted.items()])
            result.update(elapsed_seconds=awake()-start, peak_rss_bytes=peak_rss())
            write(output, result)
    finally:
        cnf.unlink(missing_ok=True)


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, packet, limit, row_path, *opts = sys.argv[1:]
    reserve, previous = opts if opts else ("0", "-")
    scan(Path(out), float(stop), Path(packet), int(limit), Path(row_path),
         Path(previous) if previous != "-" else None, float(reserve))
