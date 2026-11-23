"""Run bounded stock SAT on a stream of complete move-pair puzzle arms."""

import ctypes
from pathlib import Path
import sys

from fc1684_census import FOUND, PROGRESS, Mirror
from fc1684_common import WORK, awake, read, write
from fc1684_worker import frequency, row_literals, stock_pool

from br1619_prefix import independent_positions
from cg1426_pool import ProjectedModel, peak_rss
from fm1577_common import replay
from fm1577_encoding import witness
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues
from sm1645_prefix import restrict_worker

PAIR = ctypes.CFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_uint8),
                        ctypes.POINTER(ctypes.c_uint8), ctypes.c_int, ctypes.c_uint64)
MODULE = WORK / "cache/fc1684_stream.dylib"


def native_stream():
    native = ctypes.CDLL(str(MODULE))
    stream = native.fc1684_stream
    stream.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.c_double,
                       FOUND, PROGRESS, PAIR, ctypes.c_int, ctypes.c_char_p,
                       ctypes.POINTER(ctypes.c_uint64)]
    stream.restype = None
    return stream


def search(output, stop, packet_path, freeze_path, visited_path):
    cnf = WORK / "tmp" / f"{output.stem}.cnf.bin"
    restrict_worker([packet_path, freeze_path, output, output.with_suffix(".json.tmp"),
                     visited_path, MODULE, cnf])
    freeze, packet = read(freeze_path), read(packet_path)
    assert freeze["depth"] == 2
    stream = native_stream()
    people, n = frequency(packet), packet["n"]
    began, last = awake(), 0
    result = dict(status="BUILDING", certificate=None, verified_seconds=None,
                  first_row_arms=0, pair_arms=0, attempted=0, refuted=0,
                  deferred=0, conflicts_requested=0, candidate_filter_only="stock unit propagation",
                  frequency=people, letters=sum(map(len, packet["crib"])), cards=n)
    write(output, result)
    try:
        with cnf.open("xb") as encoded, visited_path.open("x") as visited, Mirror(encoded) as solver:
            pool = stock_pool(solver, packet)
            solver.flush()
            encoded.flush()
            count = pool.formula.counts()
            assert encoded.tell() == 4 * (count["clauses"] + count["literals"])
            result.update(status="SEARCHING", build_seconds=awake()-began, initial_cnf=count)
            state, _ = solver.propagate()
            if not state or pool.names is None:
                result.update(status="UNSAT", elapsed_seconds=awake()-began, exhausted=True)
                write(output, result)
                return
            values = ProjectedModel(FixedValues(solver))
            matrix = [pool.moves[x].inverse[i].get((old+1) % n, FALSE)
                      for x, _ in people for i in range(n) for old in range(n)]
            mtx = (ctypes.c_int * len(matrix))(*matrix)
            budgets = freeze["conflict_ladder"]
            initial, later = budgets[:freeze["rungs_per_initial_visit"]], budgets[freeze["rungs_per_initial_visit"]:]
            pending, errors = [], []

            def publish(force=False):
                nonlocal last
                now = awake()
                if force or now-last > 4:
                    last = now
                    visited.flush()
                    write(output, result | dict(elapsed_seconds=now-began, peak_rss_bytes=peak_rss(),
                                                 sat=solver.accum_stats()))

            def attempt(rows, cube, rank, trail_size, rungs):
                for budget in rungs:
                    if awake() >= stop - .65:
                        return None
                    solver.conf_budget(budget)
                    solver.dec_budget(max(12_000, 2 * pool.formula.variables))
                    found = solver.solve_limited(assumptions=list(cube))
                    result["conflicts_requested"] += budget
                    if found is False:
                        result["refuted"] += 1
                        return False
                    if found is True:
                        cert = witness(pool, values)[0]
                        assert all(tuple(cert["T"][x]) == row
                                   for (x, _), row in zip(people, rows, strict=True))
                        assert replay(packet, cert, "W4") == len(packet["crib"])
                        independent_positions(packet, cert)
                        result.update(certificate=cert, status="SAT", solved_arm=rank,
                                      verified_seconds=awake()-began, verified_at=awake(),
                                      solved_trail_size=trail_size)
                        return True
                return None

            @FOUND
            def first(_row, _gain):
                result["first_row_arms"] += 1

            @PROGRESS
            def progress(_one, _two, branches):
                result["up_branches"] = branches
                publish()

            @PAIR
            def pair(row1, row2, gain, rank):
                if awake() >= stop - .75:
                    return True
                try:
                    rows = (tuple(row1[:n]), tuple(row2[:n]))
                    result["pair_arms"] = rank
                    cube = tuple(lit for (x, _), row in zip(people, rows, strict=True)
                                 for lit in row_literals(pool, x, row) if lit != TRUE)
                    assert FALSE not in cube
                    visited.write(f"{rank} {bytes(rows[0]).hex()} {bytes(rows[1]).hex()}\n")
                    result["attempted"] += 1
                    outcome = attempt(rows, cube, rank, gain, initial)
                    if outcome is None:
                        pending.append((rows, cube, rank, gain))
                    publish()
                    return outcome is True or awake() >= stop - .75
                except Exception as error:
                    errors.append(error)
                    return True

            publish(True)
            measures = (ctypes.c_uint64 * 8)()
            stream(n, mtx, max(.01, stop-awake()-.7), first, progress, pair,
                   count["variables"], bytes(cnf), measures)
            if errors:
                raise errors[0]
            one, two, _timed, enumerated_all, branches, raw_top, raw_second, _root = measures
            result.update(first_row_arms=one, pair_arms=two, enumerated_all=bool(enumerated_all),
                          up_branches=branches, raw_top=raw_top, raw_second=raw_second)
            if enumerated_all and result["certificate"] is None:
                for budget in later:
                    deferred = []
                    for rows, cube, rank, gain in pending:
                        outcome = attempt(rows, cube, rank, gain, [budget])
                        if outcome is True:
                            break
                        if outcome is None:
                            deferred.append((rows, cube, rank, gain))
                    if result["certificate"] is not None or awake() >= stop-.65:
                        break
                    pending = deferred
            if result["certificate"] is None:
                result["status"] = "UNSAT" if enumerated_all and result["refuted"] == two else "TIME_CAP"
            result.update(exhausted=result["status"] == "UNSAT", deferred=len(pending))
            publish(True)
    finally:
        cnf.unlink(missing_ok=True)


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop, packet, plan, visited = sys.argv[1:]
    search(Path(output), float(stop), Path(packet), Path(plan), Path(visited))
