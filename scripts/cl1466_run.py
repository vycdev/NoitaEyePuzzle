"""Run and grade the bounded CLAUSELEAN synthetic puzzle experiment."""
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

from cl1466_watch import GIB, Job, OUT, PYTHON, WORK, awake, checkpoint, setup, solo
from sc1409_replay_io import parse, pin, read, verify, write

CF = Path("results/clausefresh_1453_20261119")
CS = Path("results/cribshape_1464_20261119")
ENGINE = "scripts/cs1464_engine.py"
DRIVER = "scripts/cl1466_engine.py"
CERT_LIMIT = 400


def batches(jobs):
    from cl1466_watch import supervise

    def lane(job):
        return (yield job)

    return supervise(**{job.name: lane(job) for job in jobs})


def original():
    return read(CF / "STAGE1.json")["cases"]["en1"]["solver"]


def replay_job(name, script, cap, packet, root, limit=CERT_LIMIT, *extra):
    output = WORK / "outputs" / f"{name}.json"
    return Job(name, cap, lambda begun: [PYTHON, "-B", script, "solve", packet, root, output,
                                         begun + cap - 0.8, limit, begun, *extra])


def historical_grade(case, records, expected):
    from cn1420_stages import load_numpy, validate_witness
    from nm1399_run import decrypt, encrypt
    from pf1451_pool import decide

    load_numpy()
    truth = read(verify(read(CF / "STAGE0.json")["packets"]["en1"]["answer_copy"])["path"])
    assert decrypt(case.packet(), truth["q"], truth["T"]) == truth["plaintext"]
    assert encrypt(case.packet(), truth["q"], truth["T"], truth["plaintext"]) == case.ciphertext
    for row in records:
        validate_witness(case, row)
    grade = decide(case, truth, [("clause", records)])
    if expected is not None:
        assert [r["text_sha256"] for r in records] == [r["text_sha256"] for r in expected]
        archived = decide(case, truth, [("clause", expected)])
        assert grade["c1"] == archived["c1"] and grade["best_correct"] == archived["best_correct"]
    return grade


def stage0():
    import pysolvers
    from pf1451_pool import score_config
    from pysat.solvers import Cadical300

    checkpoint("STAGE0_START", status="PINNING")
    scoring = score_config()
    historical = original()
    upstream_root = read(CF / "STAGE0.json")["implementation"][-1]
    source_pins = read(CS / "STAGE0.json")["builds"]["sat_sources"]
    runtime = [verify(spec) for spec in [
        *source_pins, next(x for x in read(CS / "FREEZE.json")["implementation"]
                           if x["path"] == ENGINE), *scoring["assets"], scoring["r2"], scoring["guard"], upstream_root,
        historical["packet"], historical["root"]["output"], historical["search"]["output"],
    ]]
    baseline = read(CS / "PILOT_SEALED.json")["runs"]["opened_en0"]
    shuffled = read(CF / "STAGE2.json")["cases"]["shuffled_en1"]["solver"]
    inputs = {"replay": [historical["packet"], historical["root"]["output"], historical["search"]["output"]],
              "block": [baseline["packet"], pin(Path(baseline["search"]["timing"]["command"][5])),
                        pin(Path(baseline["search"]["timing"]["command"][6]))],
              "shuffled": [shuffled["packet"], shuffled["root"]["output"], shuffled["search"]["output"]]}
    for specs in inputs.values():
        for spec in specs:
            verify(spec)
    with Cadical300() as solver:
        assert solver.configure({"seed": 1409}) is None
    checkpoint("PINS", status="OK", engine=pin(ENGINE), extension=pin(pysolvers.__file__),
               package=version("python-sat"), python=pin(PYTHON.resolve()), backend="CaDiCaL 3.0.0",
               selector=dict(scoring, code=pin("scripts/pf1451_pool.py")),
               runtime=runtime, inputs=inputs, native_root=upstream_root)
    timing = solo(replay_job("baseline_replay", ENGINE, 1200,
                             inputs["replay"][0]["path"], inputs["replay"][1]["path"]))
    finish_stage0(timing, inputs)


def resume_stage0():
    previous = read(OUT / "PINS.json")
    verify(previous["engine"])
    verify(next(spec for spec in read(CS / "FREEZE.json")["implementation"] if spec["path"] == ENGINE))
    for group in previous["inputs"].values():
        for spec in group:
            verify(spec)
    timing = read(WORK / "outputs/baseline_replay.timing.json")
    finish_stage0(timing, previous["inputs"])


def finish_stage0(timing, inputs):
    assert timing["watchdog"] is None
    output = WORK / "outputs/baseline_replay.json"
    result = read(output)
    expected = read(inputs["replay"][2]["path"])["certificates"]
    assert result["status"] == "TEXT_LIMIT" and len(result["certificates"]) == CERT_LIMIT
    grades = historical_grade(parse(inputs["replay"][0]["path"]), result["certificates"], expected)
    checkpoint("STAGE0", status="PASS", child=timing, replay=pin(output),
               certificates=len(expected), first=result["certificates"][0]["text_sha256"],
               nine_message_key_roundtrip=True, C1=grades["c1"], best_correct=grades["best_correct"],
               replay_note="Archive exact text was from TAILENC; clause-only C1 is independently recomputed.")



def stage1():
    import json

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    pins = read(OUT / "PINS.json")
    checkpoint("STAGE1_START", status="PROFILING", cap_seconds=300)
    jobs = [replay_job(f"profile_{name}", DRIVER, 300, packet["path"], root["path"],
                       CERT_LIMIT, "profile") for name, (packet, root, _) in pins["inputs"].items()]
    timing = batches(jobs[:2]) | batches(jobs[2:])
    profiles = {}
    for name, (_, _, archive) in pins["inputs"].items():
        path = WORK / "outputs" / f"profile_{name}.json"
        raw = read(path)
        points = [json.loads(line) for line in path.with_suffix(".profile.jsonl").read_text().splitlines()]
        old = read(archive["path"])
        assert raw["initial_cnf"] == old["initial_cnf"]
        indices = [0]
        indices.extend(min(range(len(points)), key=lambda i: abs(points[i]["elapsed"] - mark))
                       for mark in (60, 120, 180, 240, 300))
        indices.append(len(points) - 1)
        profiles[name] = dict(child=timing[f"profile_{name}"], output=pin(path),
                              detailed_trace=pin(path.with_suffix(".profile.jsonl")),
                              just_loaded=raw["just_loaded"],
                              initial_cnf=raw["initial_cnf"], initial_groups=raw["initial_families"],
                              final_groups=raw["families"], archive_end={
                                  k: old[k] for k in ("elapsed", "current_cnf", "native_clauses", "peak_rss_bytes")
                              }, samples=[points[i] for i in sorted(set(indices))])
    checkpoint("STAGE1", status="PASS", profiles=profiles)



def committed_freeze():
    path = OUT / "FREEZE.json"
    assert subprocess.check_output(["git", "show", f"HEAD:{path}"]) == path.read_bytes()
    spec = read(path)
    amendment = OUT / "FREEZE_BUILD_AMENDMENT.json"
    overrides = {}
    if amendment.exists():
        assert subprocess.check_output(["git", "show", f"HEAD:{amendment}"]) == amendment.read_bytes()
        revised = read(amendment)
        assert revised["freeze"] == pin(path)
        overrides = {item["path"]: item for item in revised["replacement_implementation_pins"]}
        assert set(overrides) == {"scripts/cl1466_inputs.py", "scripts/cl1466_run.py"}
    for pin_spec in spec["implementation"] + [spec["pins"]]:
        verify(overrides.get(pin_spec["path"], pin_spec))
    build = read(spec["pins"]["path"])
    for pin_spec in [build["engine"], build["extension"], build["python"], *build["runtime"]]:
        verify(pin_spec)
    return spec


def freeze():
    from cl1466_inputs import PLANTS, bank, original_answer_pin, seed_table
    from lb1394_common import PREFIXES
    from cl1466_lean import DESIGN
    from cl1466_inputs import GEN, STOCK_ROOT

    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    git_base = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    score = read(OUT / "PINS.json")["selector"]
    historical = read(CS / "FREEZE.json")
    verify(next(spec for spec in historical["implementation"] if spec["path"] == ENGINE))
    verify(read("results/satmove83_1408_20261118/STAGE1.json")["generated_source"] |
           {"path": str(STOCK_ROOT)})
    implementation = [pin(p) for p in sorted(Path("scripts").glob("cl1466_*.py"))]
    implementation.extend(pin(p) for p in [ENGINE, "scripts/lf1458_family.py", "scripts/fg1389_run.py",
                                          "scripts/tq1283_common.py", STOCK_ROOT, GEN])
    write(OUT / "START.json", read(WORK / "start.json") | {
        "clock": "macOS monotonic uptime", "awake_limit_seconds": 12600,
        "memory_watchdog_bytes": 4 * GIB, "disk_floor_bytes": 6 * GIB, "max_workers": 2,
    })
    checkpoint("FREEZE", status="FROZEN", base_commit=git_base, implementation=implementation,
               pins=pin(OUT / "PINS.json"), profile=pin(OUT / "STAGE1.json"),
               lean=DESIGN, selector=score, known_prefixes=PREFIXES,
               framing=dict(cards=29, names={}, structural_move=0, known_fraction="7/16",
                            readers="supplied family F, deduplicated, legal row zero, floor-00 excluded"),
               eligible_layouts=[row["id"] for row in bank()], seeds=seed_table(),
               source_answers={tag: original_answer_pin(tag) for tag in PLANTS}, null_seed=1466005000,
               null="Unchanged 1412 suffix-only shuffle of en0, same glyph counts and no doubles",
               candidate_limit=CERT_LIMIT, solver_seconds_per_arm=1200, replay_seconds=1200,
               exactness=dict(toy_seed=1466000300, toys=24, toy_child_cap_seconds=300,
                              plant_membership_child_cap=150),
               pilot=dict(case="en0", both_parallel=True, equal_elapsed_peak_reduction=0.30,
                          alternative="Lean exact nine-message certificate >=1007/1027 and old memory hit"),
               panel=dict(baselines=["en1", "fi0", "fi1"], null_engine="lean", minimum_correct=1007,
                          numerator=3, denominator=4, require_C1=True, require_null_abstention=True,
                          null_no_cert_above_readability_floor=True,
                          allowed_drop_order=["stage5 extras", "1460 cross-check", "fi1 old"]),
               scope="Opened synthetic practice only; no Eye input, no recovery gate credit")



def membership(label, cap, packet, root, answer):
    return Job(f"member_{label}", cap, lambda _: [
        PYTHON, "-B", "scripts/cl1466_checks.py", "member", packet, root, answer,
        WORK / "outputs" / f"member_{label}.json",
    ])


def stage2():
    from cl1466_inputs import build_root, root_job, root_path

    spec = committed_freeze()
    checkpoint("STAGE2_START", status="EXACTNESS_CHECKS")
    build = build_root()
    packet, root, archive = read(OUT / "PINS.json")["inputs"]["replay"]
    case = parse(packet["path"])
    root_child = solo(root_job("replay_floor", case))
    actual = read(root_path("replay_floor"))
    assert root_child["returncode"] == 0
    assert actual["root_domains"] == read(root["path"])["root_domains"]
    toy_output = WORK / "outputs/toy_exactness.json"
    timings = batches([
        replay_job("lean_replay", DRIVER, spec["replay_seconds"], packet["path"], root["path"],
                   spec["candidate_limit"], "lean"),
        Job("exhaustive_toys", spec["exactness"]["toy_child_cap_seconds"], lambda _: [
            PYTHON, "-B", "scripts/cl1466_checks.py", toy_output, spec["exactness"]["toy_seed"],
            spec["exactness"]["toys"]
        ]),
    ])
    assert all(row["returncode"] == 0 and row["watchdog"] is None for row in timings.values())
    output = WORK / "outputs/lean_replay.json"
    result = read(output)
    expected = read(archive["path"])["certificates"]
    assert result["status"] == "TEXT_LIMIT" and len(result["certificates"]) == len(expected)
    grades = historical_grade(case, result["certificates"], expected)
    toy = read(toy_output)
    member = solo(membership("replay", spec["exactness"]["plant_membership_child_cap"],
                             packet["path"], root["path"], spec["source_answers"]["en1"]["path"]))
    assert member["returncode"] == 0 and read(WORK / "outputs/member_replay.json")["status"] == "SAT"
    assert len(toy["cases"]) >= 24
    checkpoint("STAGE2", status="PASS", build=build, clamped_root_matches_floor=True,
               root_child=root_child, toy_exactness=toy, timings=timings, replay=pin(output),
               activated_compact_planted_key=member,
               replay_certificates=len(expected), replay_C1=grades["c1"])


def grade_job(label, mode):
    return Job(f"grade_{label}_{mode}", 120, lambda _: [
        PYTHON, "-B", "scripts/cl1466_grade.py", label, mode,
    ])


def execute(label, modes, spec, batch_name):
    from cl1466_inputs import packet_path, root_path

    cap = spec["solver_seconds_per_arm"]
    timing = batches([
        replay_job(f"{label}_{mode}", DRIVER, cap, packet_path(label), root_path(label),
                   spec["candidate_limit"], mode)
        for mode in modes
    ])
    return finish_arms([(label, mode) for mode in modes], timing, batch_name)


def finish_arms(arms, timing, batch_name):
    checkpoint(batch_name + "_SEALED", status="SEALED_BEFORE_GRADING", children=timing,
               outputs={name: pin(path) if path.exists() else None
                        for label, mode in arms
                        if (name := f"{label}_{mode}")
                        for path in [WORK / "outputs" / f"{name}.json"]})
    graders = batches([grade_job(label, mode) for label, mode in arms])
    assert all(g["returncode"] == 0 for g in graders.values())
    return {f"{label}_{mode}": dict(child=timing[f"{label}_{mode}"],
                                    grader=graders[f"grade_{label}_{mode}"],
                                    **read(WORK / "outputs" / f"{label}_{mode}.grade.json"))
            for label, mode in arms}


def common_peak(old, lean):
    series = [read(r["rss_trace"]["path"]) for r in (old, lean)]
    assert all(series)
    through = min(r["awake_seconds"] for r in (old, lean))

    def peak(trace, child):
        if through >= child["awake_seconds"]:
            return child["peak_rss_bytes"]
        return max((high for at, _, high in trace if at <= through), default=0)

    older, smaller = [peak(trace, child) for trace, child in zip(series, (old, lean), strict=True)]
    assert older and smaller
    return dict(common_awake_seconds=through, old_bytes=older, lean_bytes=smaller,
                reduction=1 - smaller / older)


def stage3():
    from cl1466_engine import load_case
    from cl1466_inputs import NULL, PLANTS, generate, packet_path, root_job, root_path

    spec = committed_freeze()
    prior = read(OUT / "STAGE2.json")
    assert prior["status"] == "PASS"
    verify(prior["build"]["binary"])
    checkpoint("STAGE3_START", status="REPLANTING")
    data = generate(spec)
    labels = (*PLANTS, NULL)
    jobs = [root_job(label, load_case(packet_path(label))) for label in labels]
    roots = {}
    for i in range(0, len(jobs), 2):
        roots.update(batches(jobs[i:i+2]))
    for label in labels:
        assert read(root_path(label))["status"] == "ROOT_COMPLETE"
        data[label].update(root=pin(root_path(label)), root_child=roots[f"root_{label}"])
    assert read(root_path(PLANTS[0]))["root_domains"] == read(root_path(NULL))["root_domains"]
    memberships = [membership(label, spec["exactness"]["plant_membership_child_cap"],
                              packet_path(label), root_path(label), data[label]["answer"]["path"])
                   for label in PLANTS]
    for i in range(0, len(memberships), 2):
        for name, timing in batches(memberships[i:i+2]).items():
            assert timing["returncode"] == 0 and timing["watchdog"] is None
            label = name.removeprefix("member_")
            result = read(WORK / "outputs" / f"{name}.json")
            assert result == dict(status="SAT", exact_messages=9, compact=True)
            data[label]["lean_membership"] = dict(child=timing, **result)
    checkpoint("STAGE3_INPUTS", status="PASS", cases=data, public_solver_packets_only=True)

    pilot = spec["pilot"]["case"]
    arms = execute(pilot, ("old", "lean"), spec, "STAGE3_PILOT")
    old, lean = [arms[f"{pilot}_{mode}"] for mode in ("old", "lean")]
    memory = common_peak(old["child"], lean["child"])
    memory_route = memory["reduction"] >= spec["pilot"]["equal_elapsed_peak_reduction"]
    recovery_route = bool(lean["good_certificates"] and old["child"]["watchdog"] == "memory")
    checkpoint("STAGE3", status="GO" if memory_route or recovery_route else "STOP", cases=arms,
               matched_elapsed=memory, memory_route=memory_route, recovery_route=recovery_route)


def stage4():
    from cl1466_inputs import NULL
    from cl1466_watch import remaining

    spec = committed_freeze()
    prior = read(OUT / "STAGE3.json")
    assert prior["status"] == "GO"
    checkpoint("STAGE4_START", status="PANEL")
    arms = prior["cases"].copy()
    for label in spec["panel"]["baselines"]:
        modes = ("old", "lean")
        if label == "fi1" and remaining() < 2 * spec["solver_seconds_per_arm"] + 420:
            modes = ("lean",)
        arms.update(execute(label, modes, spec, f"STAGE4_{label.upper()}"))
    arms.update(execute(NULL, ("lean",), spec, "STAGE4_NULL"))
    null = arms[f"{NULL}_lean"]
    passes = sum(arm["pass_98"] for key, arm in arms.items() if key.endswith("_lean"))
    clean = null["C1"] is None and not null["null_candidates_above_readability_floor"]
    status = "PASS" if passes >= spec["panel"]["numerator"] and clean else "FAIL"
    checkpoint("STAGE4", status=status, cases=arms, passes=passes, denominator=4,
               null_abstained=null["C1"] is None, null_clean=clean)


def campaign():
    stage2()
    stage3()
    if read(OUT / "STAGE3.json")["status"] == "GO":
        stage4()
    else:
        checkpoint("STAGE4", status="GATED_OUT", reason="Frozen pilot did not authorize the panel")


if __name__ == "__main__":
    setup()
    try:
        globals()[sys.argv[1]]()
    except Exception as error:
        checkpoint(sys.argv[1].upper() + "_ERROR", status="ERROR", reason=repr(error))
        raise
