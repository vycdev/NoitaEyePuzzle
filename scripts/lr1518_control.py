"""Measure the first replay-valid puzzle neighbour without opening answers."""
from itertools import combinations, islice
from math import ceil
from pathlib import Path
from statistics import median
import sys

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from ds1484_packets import replay
from lr1517_repair import ExactWindows, key_literals, windows
from lr1517_run import file_pool, make_requests, read_inputs
from lr1434_score import Model
from lr1518_compiled import CompiledWindow
from lr1518_runtime import OUT, PYTHON, WORK, Job, awake, checked, checkpoint, pin, read, setup, supervise, write
from sc1409_replay_io import text_hash

CAP = 120
COUNT = 10
HERE = Path(__file__).resolve()


def inputs(request):
    spec = read(request)
    case = load_case(checked(spec["packet"]))
    return case, read(checked(spec["root"])), file_pool(case, checked(spec["original"]))


def control_queries(case, pool):
    ranked = sorted(pool, key=lambda row: (-row["S"], row["rank"]))
    scorer = Model(case)
    hidden = [(j, i) for j, row in enumerate(case.crib) for i, known in enumerate(row) if known is None]
    schedules = {}
    candidates = []
    for (i, first), (k, second) in combinations(enumerate(ranked), 2):
        delta = frozenset(p for p in hidden if first["witness"]["plaintext"][p[0]][p[1]] !=
                          second["witness"]["plaintext"][p[0]][p[1]])
        if not 0 < len(delta) <= 60:
            continue
        if i not in schedules:
            schedules[i] = windows(scorer, first["witness"]["plaintext"],
                                   [row["witness"] for row in ranked[:20]])
        design = schedules[i]
        covers = [w for w in design if delta <= w]
        if covers:
            cover = min(covers, key=lambda w: (len(w), sorted(w)))
        else:
            cover = frozenset(islice(dict.fromkeys([*sorted(delta), *sorted(design[0])]), 60))
        candidates.append((i, k, delta, cover, "design" if covers else "disagreement-padded"))

    # Prefer windows already used by the pilot design, larger disagreement
    # sets within rank, and unique anchor/window queries. Also keep the
    # control anchors distinct when there are enough eligible anchors.
    candidates.sort(key=lambda row: (row[4] != "design", row[0], -len(row[2]), row[1]))
    queries = []
    seen, anchors = set(), set()
    for distinct_anchors in (True, False):
        for i, k, delta, cover, kind in candidates:
            if (i, cover) in seen or (distinct_anchors and i in anchors) or len(queries) == COUNT:
                continue
            seen.add((i, cover))
            anchors.add(i)
            queries.append(dict(seed=ranked[i]["text_sha256"], partner=ranked[k]["text_sha256"],
                                seed_C1_rank=i+1, partner_C1_rank=k+1, distance=len(delta),
                                window=sorted(cover), construction=kind))
    if not queries:
        for row in ranked[:6]:
            schedule = windows(scorer, row["witness"]["plaintext"], [r["witness"] for r in ranked[:20]])
            for window in schedule[:2]:
                queries.append(dict(seed=row["text_sha256"], partner=None, distance=0,
                                    window=sorted(window), construction="seed-feasibility"))
        queries = queries[:COUNT]
    return queries, len(candidates)


def legacy_seed(model, seed, window, deadline):
    model.solver.set_phases(key_literals(model.encoding, seed))
    fixed = model.pins(seed["plaintext"], window)
    while awake() < deadline:
        model.solver.conf_budget(120)
        model.solver.dec_budget(12000)
        result = model.solver.solve_limited(assumptions=fixed)
        if result is True:
            yield model.decode()
            return "text_limit"
        if result is False:
            return "exhausted"
    return "query_cap"


def first_result(search, case, seed, window, include_seed, deadline):
    try:
        key = next(search)
    except StopIteration as stop:
        return stop.value, None
    finally:
        search.close()
    replay(case.packet(), key)
    text, prior = key["plaintext"], seed["plaintext"]
    changed = {(j, i) for j, row in enumerate(text)
               for i, letter in enumerate(row) if letter != prior[j][i]}
    assert changed <= window and (include_seed or changed)
    return ("hit", key) if awake() <= deadline else ("query_cap", None)


class MeteredSolver(Cadical300):
    """Leave a recent counter snapshot if a per-query watchdog interrupts search."""

    def __init__(self, output):
        super().__init__()
        self.output = output
        self.snapshot_after = 0
        self.metrics = {}

    def solve_limited(self, *args, **kwargs):
        result = super().solve_limited(*args, **kwargs)
        now = awake()
        if now >= self.snapshot_after:
            self.save_progress()
            self.snapshot_after = now + 2
        return result

    def save_progress(self):
        write(self.output.with_name("progress.json"),
              dict(stats=self.accum_stats(), metrics=self.metrics))


def arm_worker(arm, query_path, output, invoked):
    query = read(query_path)
    case = load_case(checked(query["packet"]))
    root = read(checked(query["root"]))
    seed = read(checked(query["seed_key"]))
    assert text_hash(seed["plaintext"]) == query["seed"]
    window = frozenset(map(tuple, query["window"]))
    include_seed = query["partner"] is None
    deadline = invoked + CAP
    with MeteredSolver(output) as solver:
        started_build = awake()
        if arm == "compiled":
            model = CompiledWindow(solver, case, root, seed, window)
            search = model.neighbors(deadline, 1, include_seed=include_seed)
            metrics = model.metrics
        else:
            model = ExactWindows(solver, case, root)
            search = (legacy_seed(model, seed, window, deadline) if include_seed else
                      model.neighbors(seed, window, max(0, deadline-awake()), 1))
            metrics = dict(cnf=model.formula.counts(),
                           outside_assumptions=len(model.pins(seed["plaintext"], window)))
        solver.metrics = dict(**metrics, build_seconds=awake()-started_build)
        solver.save_progress()
        status, key = first_result(search, case, seed, window, include_seed, deadline)
        elapsed = awake() - invoked
        cert = None
        if key is not None:
            certificate = output.with_name("returned-key.json")
            write(certificate, key)
            cert = pin(certificate)
        write(output, dict(status=status, seconds=elapsed, text_sha256=text_hash(key["plaintext"]) if key else None,
                           certificate=cert, metrics=solver.metrics, stats=solver.accum_stats()))


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING", cap_seconds=CAP)
    original = read(Path("results/localrepair25_1517_20261120/PILOT_OUTPUTS.json"))
    archived = original["cases"]["en1"]["layouts"]["stride-15"]["request"]
    if Path(archived["path"]).is_file():
        request = checked(archived)
    else:
        request = make_requests(dict(read_inputs(["en1"])), WORK / "control_input")["en1"]["stride-15"]
    case, _, pool = inputs(request)
    assert len(pool) == 213
    queries, available = control_queries(case, pool)
    assert queries
    plan_path = OUT / "CONTROLS_PLAN.json"
    provisional = WORK / "provisional/CONTROLS_PLAN.json"
    if provisional.exists():
        prior = read(provisional)
        assert prior["queries"] == json_compatible(queries)
        checkpoint("STAGE1_WATCHDOG_RETRY", status="RESTART_SAME_QUERIES",
                   previous_plan=pin(provisional), prior_source=pin(provisional.with_name("lr1518_control.py")),
                   previous_attempts=[pin(provisional.with_name(f"controls_{arm}.json"))
                                      for arm in ("compiled", "legacy")],
                   why="A compiled bounded SAT call returned at 125.964 seconds. The completed first pair "
                       "had no hit in either arm. The interrupted arms are excluded. Restart each identical "
                       "query in a separately timed and reaped child, with cold build included for both arms.")
    checkpoint("CONTROLS_PLAN", status="FROZEN", request=pin(request),
               eligible_pairs=available, queries=queries, fallback=not available,
               cap_seconds=CAP, per_query_cold_build=True,
               pilot_cap_rule="twice the compiled hit median rounded up, with floor 11 and ceiling 120",
               code=[pin(HERE.with_name(f"lr1518_{name}.py"))
                     for name in ("control", "compiled", "domains", "runtime")])
    spec = read(request)
    keys = {row["text_sha256"]: row["witness"] for row in pool}
    inputs_dir = WORK / "control_queries"
    inputs_dir.mkdir(exist_ok=False)
    inputs_paths = []
    for index, query in enumerate(queries):
        seed = keys[query["seed"]]
        if query["partner"] is not None:
            partner = keys[query["partner"]]
            replay(case.packet(), partner)
            changes = {(j, i) for j, line in enumerate(partner["plaintext"])
                       for i, x in enumerate(line) if x != seed["plaintext"][j][i]}
            assert len(changes) == query["distance"] and changes <= set(query["window"])
        seed_path = inputs_dir / f"{index:02d}-seed.json"
        write(seed_path, seed)
        query_path = inputs_dir / f"{index:02d}-query.json"
        write(query_path, dict(**query, seed_key=pin(seed_path), packet=spec["packet"], root=spec["root"]))
        inputs_paths.append(query_path)

    def lane(arm):
        rows = []
        for index, query in enumerate(inputs_paths):
            target = WORK / f"matched_{arm}_{index:02d}"
            output = target / "result.json"
            timing = yield Job(target, CAP, lambda start: [PYTHON, "-B", HERE, arm, query, output, start])
            assert timing["reaped"]
            if timing["watchdog"]:
                progress = output.with_name("progress.json")
                row = read(progress) if progress.exists() else dict(metrics={}, stats={})
                row.update(status="query_cap" if timing["watchdog"] == "AWAKE_TIMEOUT" else timing["watchdog"],
                           seconds=timing["awake_seconds"], text_sha256=None, certificate=None)
            else:
                row = read(output)
            row.update(index=index, worker=timing)
            rows.append(row)
            write(WORK / f"matched_{arm}.json", rows)
            print(arm, index, row["status"], f"{row['seconds']:.3f}s", row["metrics"].get("cnf"), flush=True)
        return rows

    results = {}
    for arm, rows in zip(("compiled", "legacy"), supervise(lane("compiled"), lane("legacy")), strict=True):
        hits = [row["seconds"] for row in rows if row["status"] == "hit"]
        builds = [row["metrics"]["build_seconds"] for row in rows if "build_seconds" in row["metrics"]]
        conflicts = [row["stats"].get("conflicts") for row in rows if row["status"] == "query_cap"]
        results[arm] = dict(arm=arm, rows=rows, hit_count=len(hits), attempted=len(queries),
                            median_hit_seconds=median(hits) if hits else None,
                            median_build_seconds=median(builds) if builds else None,
                            capped_conflicts=conflicts)
    compiled = results["compiled"]
    passed = compiled["hit_count"] * 2 >= len(queries)
    pilot_cap = min(120, max(11, ceil(2 * compiled["median_hit_seconds"]))) if passed else None
    checkpoint("STAGE1", status="CONTINUE" if passed else "STOP_LOW_CONTROL_HITS",
               pilot_query_seconds=pilot_cap, plan=pin(plan_path), arms=results)


def json_compatible(value):
    import json
    return json.loads(json.dumps(value))


if __name__ == "__main__":
    setup()
    operation, *args = sys.argv[1:]
    if operation == "stage1":
        stage1()
    else:
        arm_worker(operation, Path(args[0]), Path(args[1]), float(args[2]))
