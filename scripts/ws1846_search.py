"""Search W4 practice keys by the number of changed directed move entries."""

import os
from pathlib import Path
import signal
import sys
from time import process_time

from pysat.card import ITotalizer

from ft1578_runtime import GIB, awake, read, write
from sc1409_replay_sat import FALSE, TRUE

BUDGET_CPU = 2400
CPU_RESERVE = 6
# Each slice has a nominal CPU allowance. Exact proofs advance the search.
ROUNDS = ((0, 12), (4, 28), (8, 50), (12, 85), (16, 125),
          (24, 170), (36, 220), (52, 200), (None, 210))


def distance(first, second):
    return sum(a != b for row, other in zip(first, second, strict=True)
               for a, b in zip(row, other, strict=True))


class EntryBounds:
    """A selected arc has zero cost exactly when it matches the proposal."""

    def __init__(self, pool, rows, largest):
        self.forced = 0
        changed = []
        for move, row in zip(pool.moves, rows, strict=True):
            for dest, old in enumerate(row):
                proposed = move.inverse[dest].get((old + 1) % pool.n, FALSE)
                if proposed == FALSE:
                    self.forced += 1
                elif proposed != TRUE:
                    changed.append(-proposed)
        assert len(set(changed)) == len(changed)
        self.variables = len(changed)
        self.thresholds = []
        limit = largest - self.forced
        if changed and limit >= 0:
            formula = pool.formula
            with formula.section("proposal_entry_bounds"), ITotalizer(
                lits=changed, ubound=min(limit, len(changed) - 1), top_id=formula.variables
            ) as counter:
                self.thresholds = list(counter.rhs)
                formula.by_family["proposal_entry_bounds"]["variables"] += (
                    counter.top_id - formula.variables)
                formula.variables = counter.top_id
                for clause in counter.cnf.clauses:
                    formula.raw(clause)

    def assumptions(self, radius):
        if radius is None or radius >= self.forced + self.variables:
            return []
        if radius < self.forced:
            return [FALSE]
        return [-self.thresholds[radius - self.forced]]


class SliceFinished(Exception):
    pass


def search(case, root, guess, end, timer_path, publish, *, rounds=ROUNDS):
    from ch1704_solver import with_deadline
    from cw1656_worker import timed_solver
    from rr1702_solver import BranchTimeout
    from sp1710_search import PrefixReplay
    from wt1694_solver import solver_for

    state = dict(status="ROOT", key=None, active_radius=None, rounds=[],
                 maximum_proved_radius=None, global_unsat=False)
    publish(state)
    if not root["root_consistent"]:
        state.update(status="UNSAT", global_unsat=True, method="unrestricted root")
        publish(state)
        return

    with solver_for("stock") as solver:
        def build():
            formula = PrefixReplay(solver, case, root, guess)
            if formula.pool.names is None:
                return formula, None
            bounds = EntryBounds(formula.pool, guess["T"],
                                 max((k for k, _ in rounds if k is not None), default=-1))
            return formula, bounds

        try:
            reader, bounds = with_deadline(end, build)
        except BranchTimeout:
            state.update(status="AWAKE_CAP", method="build deadline")
            publish(state)
            return
        if bounds is None:
            state.update(status="UNSAT", global_unsat=True, method="empty exact formula")
            publish(state)
            return
        state.update(forced_entries=bounds.forced, variable_entries=bounds.variables,
                     totalizer_thresholds=len(bounds.thresholds), build_cpu_seconds=process_time())
        last = -10.0

        def update(force=False):
            nonlocal last
            now = process_time()
            if force or now - last >= 5:
                state["reader"] = reader.stats()
                publish(state)
                last = now

        with timed_solver(solver, timer_path) as timer:
            for radius, limit in rounds:
                status, key = "AWAKE_CAP", None
                if awake() >= end:
                    break
                assumptions = bounds.assumptions(radius)
                started = process_time()
                slice_end = started + limit
                event = dict(radius=radius, allowance_cpu_seconds=limit, status="RUNNING")
                state["rounds"].append(event)
                state.update(status="SEARCHING", active_radius=radius)
                update(force=True)

                def snapshot():
                    update()
                    if process_time() >= slice_end:
                        raise SliceFinished

                if assumptions == [FALSE]:
                    status = "UNSAT"
                else:
                    try:
                        status, key, _ = reader.test(assumptions, end, timer, snapshot=snapshot)
                    except SliceFinished:
                        status = "SLICE_CAP"
                    if status == "TIME_CAP":
                        status = "AWAKE_CAP"
                event.update(status=status, cpu_seconds=round(process_time() - started, 6))
                if status == "UNSAT" and assumptions:
                    state["maximum_proved_radius"] = radius
                    # Permanent because all suffix constraints added later preserve the proof.
                    if assumptions != [FALSE]:
                        reader.pool.formula.add(-assumptions[0])
                if status == "SAT":
                    found = distance(guess["T"], key["T"])
                    assert radius is None or found <= radius
                    state.update(status=status, key=key, distance=found)
                elif status == "UNSAT" and not assumptions:
                    state.update(status=status, global_unsat=True)
                elif status == "AWAKE_CAP":
                    state["status"] = status
                update(force=True)
                if state["status"] != "SEARCHING":
                    return
            state["status"] = "AWAKE_CAP" if awake() >= end else "SCHEDULE_CAP"
            update(force=True)


def run(config, output, end, parent):
    import ch1704_native
    from fm1577_worker import limit_reads
    from lw1780_layout import install
    from rr1702_solver import timed_out
    from sh1723_guarded_worker import check_limit
    import sh1723_read_compat
    import sh1723_worker
    from unittest.mock import patch
    import wr1784_rule
    from wt1694_solver import limit_search_reads, stock

    assert os.getppid() == parent
    config = read(config)
    assets = Path(config["assets"])
    packet, proposal = map(Path, (config["packet"], config["guess"]))
    root_path = Path(config["root"]) if config.get("root") else None
    timer = assets / "deadline.dylib"
    sh1723_worker.ASSETS = assets
    check_limit(5 * GIB)
    install()
    sh1723_read_compat.install()
    signal.signal(signal.SIGALRM, timed_out)

    def publish(state):
        if os.getppid() != parent:
            raise InterruptedError("Practice controller exited")
        write(output, state | {"reader_cpu_seconds": round(process_time(), 6)})

    with wr1784_rule.exact(), patch.object(
        ch1704_native, "NATIVE_LIBRARY", assets / "sound-root.dylib"
    ):
        native = ch1704_native.NativeRoot(output.with_suffix(".native")) if root_path is None else None
        allowed = [packet, proposal, output, output.with_suffix(".json.tmp"), timer]
        if native is None:
            allowed.append(root_path)
        else:
            allowed.extend([*native.files, Path(str(native.response) + ".tmp")])
        limit_search_reads(allowed)
        limit_reads(allowed)
        case, guess = stock.load_case(packet), read(proposal)
        if native:
            publish(dict(status="BUILDING_ROOT", key=None))
            root = native.propagate(case, guess["T"], (), min(100, end - awake()))
            if root is None:
                publish(dict(status="ROOT_CAP", key=None))
                return
        else:
            root = read(root_path)
        search(case, root, guess, end, timer, publish)


if __name__ == "__main__":
    mode, config, output, end, parent = sys.argv[1:]
    if mode == "launch":
        guard = Path(read(config)["assets"]) / "footprint-2400"
        os.execv(guard, [str(guard), str(5 * GIB), str(BUDGET_CPU - CPU_RESERVE),
                         sys.executable, "-B", __file__, "run", config, output, end, parent])
    elif mode == "run":
        run(Path(config), Path(output), float(end), int(parent))
    else:
        raise ValueError(mode)
