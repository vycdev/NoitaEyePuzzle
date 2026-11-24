"""Resume an exact global L1249 copy-window search on synthetic packets."""

import argparse
from collections import Counter
from contextlib import contextmanager, nullcontext
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import signal
import sys
from time import process_time

for pool in ("OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[pool] = "1"
sys.dont_write_bytecode = True

from cg1426_pool import ProjectedModel
from cl1466_engine import load_case
from fm1577_common import awake, read, utc
from jp1746_model import build, infer, physical
from kn25_1493_eager import decode
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import FixedValues, SEED


BASE = Path("results/jointpair_1746/generated")
RUN = Path("generated/jointpair_1746")
BRIDGE = RUN / "jp1746_deadline.dylib"
MAX_RSS = 5 * 2**30
INTERVAL = 30
DONE = {"LEGAL_KEY", "PROVED_KEYLESS", "EXHAUSTED"}
STOP = False


def request_stop(_sig, _frame):
    global STOP
    STOP = True


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def sync_write(path, payload):
    """Publish one durable checkpoint containing the entire remaining frontier."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    with temp.open("w") as stream:
        json.dump(payload, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temp.replace(path)


def fingerprint(spec, branches, windows):
    return dict(packet=digest(spec["packet"]), root=digest(spec["root"]),
                proposal=digest(spec["proposal"]) if spec.get("proposal") else None,
                solver=digest(__file__), model=digest(Path(__file__).with_name("jp1746_model.py")),
                branches=sha256(json.dumps(branches, sort_keys=True).encode()).hexdigest(),
                windows=windows, enumerate_keys=bool(spec.get("enumerate_keys")))


def row_literals(model, index, row):
    return [model.moves[index].inverse[site].get((old + 1) % model.n, FALSE)
            for site, old in enumerate(row)]


def conjoin(formula, literals):
    literals = sorted(set(literals) - {TRUE})
    if FALSE in literals or not literals:
        return FALSE if literals else TRUE
    flag = formula.fresh()
    for lit in literals:
        formula.add(-flag, lit)
    formula.add(flag, *[-lit for lit in literals])
    return flag


def preference_flags(model, guess):
    """Exact equality flags for preferred key components, with unrestricted complements."""
    if not guess or model.names is None:
        return {}, []
    counts = Counter(x for body in model.case.crib for x in body if x is not None)
    letters = sorted(set(range(model.a)) - model.case.moves.keys(), key=lambda x: (counts[x], x))
    arcs = {f"row_{x}": row_literals(model, x, guess["T"][x]) for x in letters}
    arcs["reset"] = [model.names.forward[i].get(g, FALSE) for i, g in enumerate(guess["q"])]
    with model.formula.section("cube_preferences"):
        flags = {name: conjoin(model.formula, values) for name, values in arcs.items()}
    return ({name: flag for name, flag in flags.items() if flag > 1},
            [lit for values in arcs.values() for lit in values if lit > 1])


def fixed_rows(model, fixed):
    rows = {}
    if model.names is None:
        return rows
    for x, move in enumerate(model.moves):
        if x in model.case.moves:
            continue
        positions = [next((old for old, lit in row.items() if fixed(lit) > 0), None)
                     for row in move.inverse]
        if None not in positions:
            rows[x] = [(old - 1) % model.n for old in positions]
    return rows


@contextmanager
def native_deadline(fixed):
    library = ctypes.CDLL(str(BRIDGE.resolve()))
    library.jp1746_new.restype = ctypes.c_void_p
    library.jp1746_set.argtypes = [ctypes.c_void_p, ctypes.c_double, ctypes.c_double]
    library.jp1746_delete.argtypes = [ctypes.c_void_p]
    connect = getattr(fixed.library, "_ZN10CaDiCaL3006Solver18connect_terminatorEPNS_10TerminatorE")
    disconnect = getattr(fixed.library, "_ZN10CaDiCaL3006Solver21disconnect_terminatorEv")
    connect.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    disconnect.argtypes = [ctypes.c_void_p]
    timer = library.jp1746_new()
    connect(fixed.pointer, timer)
    try:
        yield lambda cpu_delta, wall: library.jp1746_set(timer, cpu_delta, wall)
    finally:
        disconnect(fixed.pointer)
        library.jp1746_delete(timer)


def new_state(pin):
    return dict(fingerprint=pin, status="BUILDING", sessions=0, cpu_seconds=0.0,
                awake_seconds=0.0, frontier=[dict(cube={}, direct=False, effort=0.0, id=0)],
                next_id=1, completed_queries=0, closed_cubes=0, closed_mass=0, witness_count=0,
                counters=dict(restarts=0, conflicts=0, decisions=0, propagations=0),
                samples=[], events=[])


def next_cube(state):
    return min(state["frontier"], key=lambda item: (
        item["cube"].get("reset") is False,
        sum(not value for value in item["cube"].values()), item["id"]))


def close_mass(state, cube):
    state["closed_cubes"] += 1
    state["closed_mass"] += 1 << (state["flag_count"] - len(cube))


def split_cube(state, item, keys, *, core):
    """Partition by the first false preference, closing the all-true core."""
    cube = item["cube"].copy()
    state["frontier"].remove(item)

    def append(values, direct):
        state["frontier"].append(dict(cube=values, direct=direct, effort=0.0, id=state["next_id"]))
        state["next_id"] += 1

    for key in keys:
        append(cube | {key: False}, False)
        cube[key] = True
    if core:
        close_mass(state, cube)
    else:
        append(cube, True)


def solve_case(spec, output, geometry, *, resume=False, cpu_budget=1800, wall=float("inf"),
               timed=True):
    """Resume disjoint unresolved cubes and skip every completed query."""
    start_cpu, start_wall = process_time(), awake()
    case, root = load_case(spec["packet"]), read(spec["root"])
    branches, exclusions = infer(case, geometry["windows"], geometry["edits"])
    with_windows = spec.get("windows", True)
    pin = fingerprint(spec, branches, with_windows)
    progress = output / "PROGRESS.json"
    state = new_state(pin)
    if progress.exists():
        if not resume:
            raise FileExistsError(f"Use --resume for {progress}")
        state = read(progress)
        if state["fingerprint"] != pin:
            raise ValueError("Checkpoint fingerprint mismatch")
        if state["status"] in DONE:
            return state
    state["sessions"] += 1
    initial_cpu = state["cpu_seconds"]
    initial_wait = state["awake_seconds"]
    initial_stats = state["counters"].copy()

    def store(solver=None, **fields):
        state.update(fields)
        state.update(utc=utc(), cpu_seconds=round(initial_cpu + process_time() - start_cpu, 6),
                     awake_seconds=round(initial_wait + awake() - start_wall, 6))
        if solver is not None:
            current = solver.accum_stats()
            state["counters"] = {key: total + current[key] for key, total in initial_stats.items()}
        sync_write(progress, state)

    state.update(surviving_branches=[dict(index=b["index"], edits=b["edits"],
                                         windows=len({run["window"] for run in b["runs"]}),
                                         clean_runs=len(b["runs"]),
                                         tied_letters=sum(len(g) - 1 for g in b["groups"]))
                                    for b in branches],
                 branch_exclusions=exclusions)
    if with_windows and not branches:
        state.update(flag_count=0, closed_cubes=1, closed_mass=1, frontier=[])
        store(status="PROVED_KEYLESS", reason="No allowed repair admits the crib and glyph pairs")
        return state
    store(status="BUILDING")
    guess = read(spec["proposal"]) if spec.get("proposal") else None
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, branches, windows=with_windows)
        flags, preferred = preference_flags(model, guess)
        assert state.get("flag_count", len(flags)) == len(flags)
        state.update(flag_count=len(flags), flags=list(flags), formula=model.formula.family_counts(),
                     topology=dict(model.topology))
        preferred_set = set(preferred)
        solver.set_phases([lit for lit in model.formula.phases if -lit not in preferred_set] + preferred)
        fixed = FixedValues(solver)
        consistent, _ = solver.propagate()
        state.setdefault("initial_fixed_rows", fixed_rows(model, fixed) if consistent else {})
        if not consistent:
            state.update(frontier=[], closed_mass=1 << len(flags), closed_cubes=1)
            status = "EXHAUSTED" if state["witness_count"] else "PROVED_KEYLESS"
            store(solver, status=status, reason="Global formula rejected by propagation")
            return state
        for index in range(state["witness_count"]):
            key = read(output / f"witness_{index}.json")["key"]
            pushes = [[row.index((old - 1) % case.n) for old in range(case.n)] for row in key["T"]]
            model.block(key, pushes)
        state["events"].append(dict(event="session", session=state["sessions"],
                                    completed_queries=state["completed_queries"],
                                    cube_ids=[c["id"] for c in state["frontier"]]))
        store(solver, status="SEARCHING")
        next_sample = awake()
        packet = case.packet() | dict(sites=case.readers, names=list(case.names.items()),
                                      moves=list(case.moves.items()))
        with (native_deadline(fixed) if timed else nullcontext()) as timer:
            while state["frontier"] and not STOP and awake() < wall:
                elapsed = initial_cpu + process_time() - start_cpu
                if elapsed >= cpu_budget or resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > MAX_RSS:
                    break
                item = next_cube(state)
                active = [flags[name] if value else -flags[name] for name, value in item["cube"].items()]
                extras = [] if item["direct"] else [name for name in flags if name not in item["cube"]]
                if not extras:
                    item["direct"] = True
                if awake() >= next_sample:
                    state["samples"].append(dict(cpu_seconds=round(elapsed, 3),
                                                 decisions=initial_stats["decisions"] + solver.accum_stats()["decisions"],
                                                 conflicts=initial_stats["conflicts"] + solver.accum_stats()["conflicts"],
                                                 fixed_rows=sorted(fixed_rows(model, fixed)),
                                                 closed_mass=state["closed_mass"],
                                                 open_cubes=len(state["frontier"]), active_cube=item["id"],
                                                 direct=item["direct"]))
                    store(solver)
                    next_sample = awake() + INTERVAL
                before = process_time()
                attempts = active + [flags[name] for name in extras]
                if timer:
                    timer(min(1.0, cpu_budget - elapsed), wall)
                    solver.conf_budget(320)
                    solver.dec_budget(max(12000, 2 * model.formula.variables))
                    result = solver.solve_limited(assumptions=attempts)
                else:
                    result = solver.solve(assumptions=attempts)
                item["effort"] += process_time() - before
                if result is True:
                    key, pushes = decode(model, ProjectedModel(fixed))
                    audited = physical(packet, key, branches if with_windows else [dict(index=-1, runs=[])])
                    assert audited is not None
                    sync_write(output / f"witness_{state['witness_count']}.json", dict(key=key, replay=audited))
                    state["witness_count"] += 1
                    state["completed_queries"] += 1
                    if not spec.get("enumerate_keys"):
                        store(solver, status="LEGAL_KEY", fixed_rows=fixed_rows(model, fixed))
                        return state
                    model.block(key, pushes)
                    store(solver)
                    if spec.get("pause_after_witness") == state["witness_count"]:
                        store(solver, status="CAPPED", reason="Requested witness checkpoint")
                        return state
                elif result is False:
                    core = set(solver.get_core() or [])
                    bad = [name for name in extras if flags[name] in core]
                    state["completed_queries"] += 1
                    state["events"].append(dict(event="unsat", cube=item["id"], extra_core=bad))
                    if bad:
                        split_cube(state, item, bad, core=True)
                    else:
                        state["frontier"].remove(item)
                        close_mass(state, item["cube"])
                    store(solver)
                elif not item["direct"] and item["effort"] >= 12:
                    item.update(direct=True, effort=0.0)
                    store(solver)
                elif item["direct"] and item["effort"] >= 60:
                    variable = next((name for name in flags if name not in item["cube"]), None)
                    if variable:
                        split_cube(state, item, [variable], core=False)
                    else:
                        item["effort"] = 0.0
                    store(solver)
        rows = fixed_rows(model, fixed)
        status = "CAPPED" if state["frontier"] else "EXHAUSTED" if state["witness_count"] else "PROVED_KEYLESS"
        assert state["frontier"] or state["closed_mass"] == (1 << len(flags))
        store(solver, status=status, fixed_rows=rows, peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return state


def root_control(spec, output):
    state = read(output / "PROGRESS.json")
    if "initial_fixed_rows" not in state or "rows_without_windows" in state:
        return state
    case = load_case(spec["packet"])
    before = process_time()
    with Cadical300() as solver:
        model = build(solver, case, read(spec["root"]), [], windows=False)
        consistent, _ = solver.propagate()
        rows = fixed_rows(model, FixedValues(solver)) if consistent else {}
    state.update(rows_without_windows=rows, root_control_cpu_seconds=round(process_time() - before, 3))
    sync_write(output / "PROGRESS.json", state)
    return state


def task(args):
    plan = read(args.plan)
    jobs = [job for job in plan["cases"] if not args.case or job["label"] == args.case]
    if not jobs:
        raise ValueError(f"No matching case in {args.plan}")
    workers = int(os.environ.get("LONGJOB_WORKERS", "1"))
    if workers not in (1, 2):
        raise ValueError("LONGJOB_WORKERS must be 1 or 2")
    if args.case or args.pilot:
        workers = 1
    manifest = dict(workers=workers, update_interval_seconds=INTERVAL,
                    cases={j["label"]: str(args.output / j["label"] / "PROGRESS.json") for j in jobs},
                    utc=utc())
    sync_write(args.output / "PROGRESS.json", manifest)
    wall = args.deadline if args.deadline is not None else awake() + 47 * 3600

    def run(cases):
        for job in cases:
            if STOP or awake() >= wall:
                break
            result = solve_case(job, args.output / job["label"], job.get("geometry", plan["geometry"]),
                                resume=args.resume, cpu_budget=args.cpu_seconds, wall=wall)
            if args.root_control and not STOP and awake() < wall:
                result = root_control(job, args.output / job["label"])
            print(job["label"], result["status"], result["cpu_seconds"], flush=True)

    child = None
    if workers == 2 and len(jobs) > 1:
        child = os.fork()
        if child == 0:
            try:
                run(jobs[1::2])
            except BaseException:
                import traceback
                traceback.print_exc()
                os._exit(1)
            os._exit(0)
        run_jobs = jobs[::2]
    else:
        run_jobs = jobs
    try:
        run(run_jobs)
    finally:
        if child:
            if STOP or sys.exc_info()[0] is not None:
                os.kill(child, signal.SIGTERM)
            _, status = os.waitpid(child, 0)
            if status:
                raise SystemExit(f"The second puzzle worker exited with status {status}")
    manifest.update(utc=utc(), states={k: read(v)["status"] for k, v in manifest["cases"].items()
                                      if Path(v).exists()})
    sync_write(args.output / "PROGRESS.json", manifest)


def main():
    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=RUN / "pilot.json")
    parser.add_argument("--output", type=Path, default=BASE)
    parser.add_argument("--case")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--root-control", action="store_true")
    parser.add_argument("--deadline", type=float)
    parser.add_argument("--cpu-seconds", type=float, default=47 * 3600)
    task(parser.parse_args())


if __name__ == "__main__":
    main()
