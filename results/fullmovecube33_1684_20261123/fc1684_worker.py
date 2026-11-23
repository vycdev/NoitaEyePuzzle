"""Partition the stock W4 puzzle prefix by complete relative move rows."""
from collections import Counter
import ctypes
from itertools import combinations, permutations
from pathlib import Path
import sys
from time import process_time

from fc1684_common import awake, read, write

from br1619_prefix import independent_positions
from cg1426_pool import ProjectedModel, peak_rss
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import replay
from fm1577_encoding import build, witness
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED

DERANGEMENTS = {k: [p for p in permutations(range(k)) if all(i != x for i, x in enumerate(p))]
                for k in (0, 2, 3, 4)}


class Deadline(Exception):
    pass


def frequency(packet):
    counts = Counter(x for body in packet["crib"] for x in body)
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:2]


def stock_pool(solver, packet):
    case = LayoutCase(**(packet | {field: dict(packet[field]) for field in ("moves", "names")}))
    assert all(body and None not in body for body in case.crib)
    solver.configure({"seed": SEED})
    pool = build(solver, case, "W4")
    assert not pool.deferred_copies
    solver.set_phases(pool.formula.phases)
    return pool


def row_literals(pool, letter, row):
    return tuple(pool.moves[letter].inverse[dest].get((old + 1) % pool.n, FALSE)
                 for dest, old in enumerate(row))


def row_arms(solver, pool, letter, parent, probe):
    """Yield (full row, chosen literals, full trail size) under the parent."""
    n = pool.n
    ok, implied = probe(parent)
    if not ok:
        return
    implied = set(implied)
    matrix = [
        {((old - 1) % n): lit for old, lit in arcs.items() if -lit not in implied}
        for arcs in pool.moves[letter].inverse
    ]
    # A positive one-hot arc in the existing trail is the sole possible arc.
    for site, choices in enumerate(matrix):
        forced = [old for old, lit in choices.items() if lit == TRUE or lit in implied]
        if forced:
            assert len(forced) == 1
            matrix[site] = {forced[0]: choices[forced[0]]}
    required = tuple(site for site, choices in enumerate(matrix) if site not in choices)
    optional = tuple(site for site, choices in enumerate(matrix)
                     if site in choices and len(choices) > 1)
    identity = tuple(range(n))
    for size, derangements in DERANGEMENTS.items():
        if not len(required) <= size <= len(required) + len(optional):
            continue
        for extra in combinations(optional, size - len(required)):
            sites = tuple(sorted(required + extra))
            choices = [{index: matrix[site][old] for index, old in enumerate(sites)
                        if old != site and old in matrix[site]} for site in sites]
            if not all(choices):
                continue
            options = [route for route in derangements
                       if all(old in allowed for old, allowed in zip(route, choices, strict=True))]
            if not options:
                continue
            displaced = set(sites)
            stationary = tuple(matrix[i][i] for i in identity if i not in displaced and matrix[i][i] != TRUE)
            guards = tuple(-matrix[i][i] for i in sites if i in matrix[i])
            # These guards are implied by the selected arcs via the stock
            # exactly-one clauses. Pruning here preserves the full-row test.
            if len(options) > 1 and not probe(parent + stationary + guards)[0]:
                continue
            for route in options:
                changed = tuple(allowed[old] for old, allowed in zip(route, choices, strict=True))
                cube = stationary + tuple(lit for lit in changed if lit != TRUE)
                compatible, trail = probe(parent + cube)
                if compatible:
                    row = list(identity)
                    for site, old in zip(sites, route, strict=True):
                        row[site] = sites[old]
                    yield tuple(row), cube, len(trail)


def worker(mode, packet, stop, emit, freeze=None, one_row=None):
    start, cpu = awake(), process_time()
    people = frequency(packet)
    probes = 0
    status, certificate, verified, solved_arm = "RUNNING", None, None, None
    sizes, rounds = {}, []
    arms = []
    remaining = []
    scan_rows = 0
    stage = "build"
    with CheckedCadical() as solver:
        pool = stock_pool(solver, packet)
        built = awake() - start
        initial = pool.formula.counts()
        last = start

        def save(force=False):
            nonlocal last
            if not force and awake() - last < 5:
                return
            last = awake()
            emit(dict(status=status, stage=stage, cards=packet["n"], letters=sum(map(len, packet["crib"])),
                      most_frequent=people, initial_cnf=initial, build_seconds=built,
                      elapsed_seconds=last-start, cpu_seconds=process_time()-cpu,
                      peak_rss_bytes=peak_rss(), sat=solver.accum_stats(), probes=probes,
                      sizes=sizes, completed_first_rows=scan_rows, rounds=rounds, remaining=len(remaining),
                      certificate=certificate, first_verified_awake_seconds=verified,
                      solved_arm=solved_arm))

        def guard():
            if awake() >= stop - .6:
                raise Deadline

        def probe(lits):
            nonlocal probes
            probes += 1
            if probes % 64 == 0:
                guard()
                save()
            return solver.propagate(assumptions=list(lits))

        try:
            guard()
            save(True)
            if pool.names is None or not probe(())[0]:
                status = "UNSAT"
            else:
                stage = "one_row"
                first = people[0][0]
                if one_row is None:
                    parents = []
                    sizes["one_row"] = dict(count=0, exact=False)
                    for item in row_arms(solver, pool, first, (), probe):
                        parents.append(item)
                        sizes["one_row"]["count"] += 1
                    sizes["one_row"]["exact"] = True
                else:
                    parents = [(tuple(row), tuple(lit for lit in row_literals(pool, first, row) if lit != TRUE),
                                trail) for row, trail in one_row]
                    sizes["one_row"] = dict(count=len(parents), exact=True)
                arms = [((row,), cube, score) for row, cube, score in parents]
                depth = 2 if mode == "two" or (mode == "solve" and freeze["depth"] == 2) else 1
                if depth == 2:
                    stage = "two_rows"
                    second = people[1][0]
                    sizes["two_rows"] = dict(count=0, exact=False)
                    arms = []
                    for first_row, parent, _ in parents:
                        for row, cube, score in row_arms(solver, pool, second, parent, probe):
                            arms.append(((first_row, row), parent + cube, score))
                            sizes["two_rows"]["count"] += 1
                        scan_rows += 1
                        guard()
                    sizes["two_rows"]["exact"] = True
                if not arms:
                    status = "UNSAT"
                elif mode != "solve":
                    status = "COUNTED"
                else:
                    stage = "solve"
                    values = ProjectedModel(FixedValues(solver))
                    ordered = sorted(arms, key=lambda item: (-item[2], item[0]))
                    remaining = list(enumerate(ordered, 1))
                    round_index = 0
                    while remaining and certificate is None:
                        budget = freeze["conflicts"][min(round_index, len(freeze["conflicts"]) - 1)]
                        round_index += 1
                        record = dict(round=round_index, budget=budget, tried=0, refuted=0, deferred=0,
                                      start_open=len(remaining), start_seconds=awake()-start)
                        rounds.append(record)
                        deferred = []
                        for rank, (rows, cube, score) in remaining:
                            guard()
                            solver.conf_budget(budget)
                            solver.dec_budget(max(12_000, 2 * pool.formula.variables))
                            result = solver.solve_limited(assumptions=list(cube))
                            record["tried"] += 1
                            if result is False:
                                record["refuted"] += 1
                            elif result is None:
                                deferred.append((rank, (rows, cube, score)))
                                record["deferred"] += 1
                            else:
                                certificate = witness(pool, values)[0]
                                assert all(tuple(certificate["T"][x]) == row
                                           for (x, _), row in zip(people, rows))
                                assert replay(packet, certificate, "W4") == len(packet["crib"])
                                independent_positions(packet, certificate)
                                verified = awake() - start
                                solved_arm = dict(rank=rank, trail_size=score)
                                break
                            save()
                        remaining = deferred
                        record["end_seconds"] = awake()-start
                    status = "SAT" if certificate is not None else "UNSAT"
        except Deadline:
            status = "TIME_CAP"
        save(True)
    return arms


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop, mode, packet_path, arm_path, extra = sys.argv[1:]
    output, arm_path = Path(output), Path(arm_path)
    one_row = [([*rows[0]], trail) for rows, trail in read(extra)] if mode == "two" else None
    freeze = read(extra) if mode == "solve" else None
    arms = worker(mode, read(packet_path), float(stop), lambda result: write(output, result),
                  freeze=freeze, one_row=one_row)
    if mode == "one":
        write(arm_path, [[rows, trail] for rows, _, trail in arms])
    if mode == "two":
        summary = read(output)
        if summary["sizes"].get("two_rows", {}).get("exact"):
            write(arm_path, [[rows, trail] for rows, _, trail in arms])


if __name__ == "__main__":
    main()
