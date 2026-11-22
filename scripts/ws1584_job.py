"""Stage, verify, and resume the proposed W4 whole-text long job."""
import fcntl
import math
from pathlib import Path
import shutil
import sys

from fm1577_common import GIB, awake, read, replay, write
from gp1581_runtime import pin
from ws1584_plants import LANGUAGES, paths
from ws1584_runtime import HARD_LIMIT, OUT, ROOT, WORK, checkpoint, resources, run_child, setup
from ws1584_scale import EAGER, grade, power_fit, tally_tag

JOB = WORK / "job"
SPEC = OUT / "JOB.json"
LAZY = ROOT / "scripts/wd1579_worker.py"
TOTAL = 48 * 3600
NULL_CAP = 1800
MAX_CASE = 9 * 3600
BASE = {"EN": 56.40, "FI": 124.37}
L1249_GROWTH = {"EN": 21.7, "FI": 34.2}


def curve_model(results, language):
    samples = [(29, BASE[language])]
    limits = []
    for row in results.values():
        if row["language"] != language:
            continue
        plant = row.get("plant", {})
        if row["status"] == "SAT":
            samples.append((row["cards"], plant["first_certificate_seconds"]))
        if row["status"] == "TIME_CAP":
            limits.append((row["cards"], plant["elapsed_awake_seconds"]))
    measured_fit = power_fit(samples)
    fallback = math.log(L1249_GROWTH[language]) / math.log(37 / 29)
    slope = max(0.0, measured_fit["exponent"]) if measured_fit else fallback
    return dict(observations=samples, censored_bounds=limits, fit=measured_fit,
                extrapolation_exponent=slope, fallback="1568 L1249 exponent" if not measured_fit else None)


def case_budget(curve, n):
    # Scale from the strongest smaller observation or cap, leaving margin for
    # the change of practice key and shared-core load.
    times = [(t * (n / old) ** curve["extrapolation_exponent"])
             for old, t in curve["observations"] + curve["censored_bounds"] if old <= n]
    seconds = min(MAX_CASE, max(3600, 2.0 * max(times)))
    return min(MAX_CASE, 60 * math.ceil(seconds / 60))


def prepare():
    start = read(OUT / "START.json")["start_awake"]
    checkpoint("STAGE4_START", start, status="RUNNING", resources=resources())
    if awake() >= start + HARD_LIMIT:
        raise TimeoutError("No awake budget remains for packaging")
    sizes = read(OUT / "STAGE2.json")["rows"]
    scale = read(OUT / "STAGE3.json")
    tested = scale["results"]
    curves = {lang: curve_model(tested, lang) for lang in LANGUAGES}
    # A job can start at a time-capped frontier. A search RSS cap calls for
    # trying the pinned lazy variant on that frontier before climbing.
    memory_stops = [row["cards"] for row in tested.values() if row["status"] == "MEMORY_CAP"]
    lazy_frontier = min(memory_stops, default=None)
    if scale["status"] == "SOUNDNESS_ALARM":
        raise RuntimeError("The physical certificate alarm must be resolved before another search")

    cases = []
    eligible = [row for row in sizes.values() if row.get("load_status") == "SAT" and 33 <= row["cards"] <= 64]
    originals = {record["path"]: record for plant in read(OUT / "STAGE1.json")["plants"].values()
                 for record in plant["files"]}
    (JOB / "inputs").mkdir(parents=True, exist_ok=True)
    for row in eligible:
        n, lang = row["cards"], row["language"]
        tag = tally_tag(n, lang)
        short = tested.get(tag, {})
        from_short = short.get("status")
        certified = from_short == "SAT"
        complete = certified and short.get("shuffle", {}).get("status") in {"UNSAT", "UNSAT_ROOT"}
        files = {}
        for role, path in zip(("plant", "key", "shuffle"), paths(n, lang), strict=True):
            assert pin(path) == originals[str(path.relative_to(ROOT))]
            staged = JOB / "inputs" / path.name
            shutil.copyfile(path, staged)
            files[role] = pin(staged)
        engine = "lazy" if lazy_frontier is not None and n >= lazy_frontier else "eager"
        cases.append(dict(id=tag, cards=n, language=lang, inputs=files,
                          eager_load_rss_bytes=row["load_rss_bytes"],
                          engine=engine, done_in_step1584=complete,
                          certified_in_step1584=certified,
                          shuffle_budget_seconds=NULL_CAP,
                          plant_budget_seconds=case_budget(curves[lang], n)))
    planned = 0
    for case in cases:
        if case["done_in_step1584"]:
            case["included_in_first_request"] = False
            continue
        cost = case["shuffle_budget_seconds"]
        if not case["certified_in_step1584"]:
            cost += case["plant_budget_seconds"]
        case["included_in_first_request"] = planned + cost <= TOTAL
        if not case["included_in_first_request"]:
            # Do not jump over an unresolved smaller case to save budget.
            break
        planned += cost
    for case in cases:
        case.setdefault("included_in_first_request", False)
    tracked = read(OUT / "STAGE0.json")["worker"]
    lazy_sources = [LAZY, ROOT / "scripts/wd1579_lazy.py"] if lazy_frontier is not None else []
    code = [tracked, *map(pin, [*lazy_sources, Path(__file__), ROOT / "scripts/ws1584_scale.py",
                                 ROOT / "scripts/ws1584_runtime.py"])]
    analysis83 = {}
    for lang in LANGUAGES:
        row = sizes[tally_tag(83, lang)]
        extrapolation = curves[lang]
        coefficient = extrapolation["observations"][-1]
        seconds = coefficient[1] * (83 / coefficient[0]) ** extrapolation["extrapolation_exponent"]
        analysis83[lang] = dict(load_status=row.get("load_status"),
                                estimated_load_peak_bytes=row.get("estimated_load_peak_bytes"),
                                clauses=(row.get("cnf") or {}).get("clauses"),
                                extrapolated_single_plant_seconds=seconds,
                                runtime_kind="Illustrative timing extrapolation. Memory and caps take precedence.")
    write(SPEC, dict(status="READY_TO_REQUEST", request_after="FULLTEXTLONG completes",
                     invoked_now=False, max_awake_seconds=TOTAL, first_request_budget_seconds=planned,
                     rss_limit_bytes=6 * GIB, single_child=True, threads=1, curves=curves,
                     lazy_frontier=lazy_frontier, estimates83=analysis83, code=code, cases=cases))
    spec = verify()
    checkpoint("STAGE4", start, status=spec["status"], spec=pin(SPEC),
               staged_pairs=len(cases), scheduled_pairs=sum(case["included_in_first_request"] for case in cases),
               native_children_launched=0)


def verify():
    from gp1581_pilot import verify_worker

    spec = read(SPEC)
    assert verify_worker() == spec["code"][0]
    assert all(pin(ROOT / rec["path"]) == rec for rec in spec["code"])
    for case in spec["cases"]:
        files = case["inputs"]
        for rec in files.values():
            path = ROOT / rec["path"]
            assert path.parent == JOB / "inputs" and pin(path) == rec
        planted, key, shuffle = (read(ROOT / files[name]["path"]) for name in ("plant", "key", "shuffle"))
        assert planted["crib"] == shuffle["crib"] and planted["ciphertext"] != shuffle["ciphertext"]
        assert planted["n"] == shuffle["n"] == case["cards"]
        assert not planted["names"] and not planted["moves"] and replay(planted, key, "W4") == 9
    print("Verified", len(spec["cases"]), "open job input pairs", flush=True)
    return spec


def run_unit(spec, state, path, case, role):
    unit_id = f"{case['id']}-{role}"
    unit = state["units"].setdefault(unit_id, [])
    if unit and unit[-1]["status"] not in {"RUNNING", "RESOURCE_BLOCK", "TIME_BLOCK"}:
        terminal = unit[-1]
        if terminal.get("output"):
            assert pin(ROOT / terminal["output"]["path"]) == terminal["output"]
        return terminal["status"]
    budget = case["plant_budget_seconds" if role == "plant" else "shuffle_budget_seconds"]
    if state["charged_seconds"] + budget > spec["max_awake_seconds"]:
        return "JOB_BUDGET"
    directory = JOB / "runs" / unit_id / str(len(unit) + 1)
    output = directory / "snapshot.json"
    engine = LAZY if case["engine"] == "lazy" else EAGER
    argv = [engine, "W4", ROOT / case["inputs"][role]["path"], output, "{start}", "{cap}", "-"]
    if engine == EAGER:
        argv.append("-")
    # Charge an abandoned attempt its reserved budget. Completed attempts are
    # settled using the measured awake time. SAT state is never reused.
    attempt = dict(status="RUNNING", reserved_seconds=budget)
    unit.append(attempt)
    state["charged_seconds"] += budget
    write(path, state)
    directory.mkdir(parents=True, exist_ok=False)
    run = run_child(argv, output, budget, awake() + budget + 125)
    attempt.update(run)
    state["charged_seconds"] += run.get("elapsed_awake_seconds", 0) - budget
    if run["status"] == "SAT":
        try:
            cert = read(output)["certificate"]
            packet = read(ROOT / case["inputs"][role]["path"])
            if role == "plant":
                result = grade(packet, read(ROOT / case["inputs"]["key"]["path"]), cert)
                attempt.update(grade=result, status="SAT" if result["passed"] else "ENTRY_MISMATCH")
            else:
                assert replay(packet, cert, "W4") == 9
                attempt["status"] = "SOUNDNESS_ALARM"
        except (AssertionError, KeyError, ValueError) as exc:
            attempt.update(status="REPLAY_ERROR", replay_error=repr(exc))
    write(path, state)
    return attempt["status"]


def run_locked():
    spec = verify()
    path = JOB / "progress.json"
    identity = pin(SPEC)
    state = read(path) if path.exists() else dict(spec=identity, charged_seconds=0, units={})
    assert state["spec"] == identity
    for case in spec["cases"]:
        if case["done_in_step1584"]:
            continue
        if not case["included_in_first_request"]:
            break
        plant = "SAT" if case["certified_in_step1584"] else run_unit(spec, state, path, case, "plant")
        if plant != "SAT":
            print(case["id"], "plant", plant, flush=True)
            return
        shuffle = run_unit(spec, state, path, case, "shuffle")
        if shuffle not in {"UNSAT", "UNSAT_ROOT"}:
            print(case["id"], "shuffle", shuffle, flush=True)
            return
    print("Finished scheduled W4 job units", flush=True)


def run():
    with (JOB / "run.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run_locked()


if __name__ == "__main__":
    setup()
    command, = sys.argv[1:]
    {"prepare": prepare, "verify": verify, "run": run}[command]()
