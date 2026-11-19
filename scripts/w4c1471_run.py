"""Orchestrate the timed W4 compact-clause synthetic practice runs."""
from pathlib import Path
import json
import shutil
import subprocess
import sys

from w4c1471_watch import Job, OUT, PYTHON, WORK, GIB, checkpoint, remaining, setup, solo, supervise
from sc1409_replay_io import pin, read, verify, write

CL = Path("results/clauselean_1466_20261119")
W4 = Path("results/w4exact_1414_20261118")
LANE1 = Path.home() / "code/NoitaEyePuzzle"
W4_BULK = LANE1 / "generated/w4x1414"
DRIVER = "scripts/w4c1471_engine.py"
PLANT_INPUTS = Path("generated/hw1321/moves.npz")
CAP, LIMIT = 1200, 400


def jobs(*batch):
    def lane(job):
        return (yield job)
    return supervise(**{job.name: lane(job) for job in batch})


def solve_job(name, packet, root, law="W4", cap=CAP, driver=DRIVER):
    return Job(name, cap, lambda start: [
        PYTHON, "-B", driver, "solve", packet, root, WORK / f"outputs/{name}.json",
        start + cap - .8, LIMIT, start, law,
    ])


def pinned_commit():
    revision = subprocess.check_output(["git", "rev-parse", "2c8154cd2^{commit}"], text=True).strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"], check=True)
    paths = [
        "notes/CLAUSELEAN_20261119.md", "notes/FRESHGATE716C_20261118.md",
        "scripts/cl1466_engine.py", "scripts/cl1466_lean.py", "scripts/cs1464_engine.py",
        "scripts/pf1451_pool.py", "scripts/lr1434_score.py", "scripts/hw1321_run.py",
        "scripts/tq1283_model.py", "scripts/w4x1414_setup.py", "scripts/w4x1414_moves.h",
        "scripts/w4x1414_common.py", CL / "STAGE3_INPUTS.json", CL / "STAGE4_EN1_SEALED.json",
        W4 / "PLANT_FREEZE.json", W4 / "STAGE1_CATALOGUE.json",
    ]
    for path in paths:
        assert subprocess.check_output(["git", "show", f"{revision}:{path}"]) == Path(path).read_bytes(), path
    return revision, [pin(path) for path in paths]


def opened_replay():
    specs = read(CL / "STAGE3_INPUTS.json")["cases"]["en1"]
    assert specs["layout"] == "floor-02-rev"
    archive = read(CL / "STAGE4_EN1_SEALED.json")["outputs"]["en1_lean"]
    return {k: verify(v) for k, v in dict(
        packet=specs["packet"], root=specs["root"], answer=specs["answer"], archive=archive
    ).items()}


def stage0():
    start = read(WORK / "start.json")
    write(OUT / "START.json", dict(start, clock="Darwin CLOCK_UPTIME_RAW",
                                  workers=2, minimum_launch_disk_gib=6,
                                  watchdog_gib=4, synthetic_only=True))
    checkpoint("STAGE0_START", status="PINNING")
    revision, sources = pinned_commit()
    replay = opened_replay()
    hist = read(CL / "PINS.json")
    runtime = [verify(p) for p in [hist["python"], hist["extension"], hist["selector"]["r2"],
                                  hist["selector"]["guard"], *hist["selector"]["assets"]]]
    catalogue = read(W4 / "STAGE1_CATALOGUE.json")["dump"]
    catalogue = verify(catalogue | {"path": str(LANE1 / catalogue["path"])})
    sampler = read("results/widerefill_1377_20261117/CATALOGUE.json")["moves"]
    sampler = verify(sampler | {"path": str(PLANT_INPUTS)})
    checkpoint("PINS", status="PASS", commit=revision, sources=sources, runtime=runtime,
               replay=replay, catalogue=catalogue, sampler=sampler,
               convention="Read current reader, cyclic pull (i+1) mod n, then apply W4 row.")
    # Recompile Python engine sources in repository-local storage and rebuild
    # the native layout-aware root used by the pinned packet.
    import py_compile
    native_spec = read(CL / "STAGE3_INPUTS.json")["cases"]["en1"]["root_child"]["command"]
    source = Path(native_spec[0] + ".cpp")
    amendment = read(CL / "FREEZE_BUILD_AMENDMENT.json")
    expected = subprocess.check_output(["git", "show", f"{revision}:{CL}/FREEZE_BUILD_AMENDMENT.json"])
    assert json.loads(expected) == amendment
    source_pin = verify(read(CL / "STAGE2.json")["build"]["source"])
    assert source_pin["path"] == str(source)
    shutil.copyfile(source, WORK / "root_legacy.cpp")
    for path in ("scripts/cl1466_engine.py", "scripts/cl1466_lean.py", "scripts/cs1464_engine.py"):
        py_compile.compile(path, cfile=str(WORK / "cache" / (Path(path).stem + ".pyc")), doraise=True)
    obj, exe = WORK / "root_legacy.o", WORK / "root_legacy"
    compile_child = solo(Job("compile_legacy", 90, lambda _: [
        "clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts",
        "-c", WORK / "root_legacy.cpp", "-o", obj,
    ]))
    link_child = solo(Job("link_legacy", 30, lambda _: ["clang++", obj, "-o", exe]))
    root = WORK / "inputs/replay.root.json"
    export = solo(Job("root_replay", 90, lambda _: [
        exe, native_spec[1], root, "root", native_spec[-1],
    ]))
    old_root = read(replay["root"]["path"])
    rebuilt_root = read(root)
    for field in ("status", "root_domains"):
        assert rebuilt_root[field] == old_root[field], field
    checkpoint("STAGE0_BUILD", status="PASS", root=pin(root),
               native_source=pin(WORK / "root_legacy.cpp"), compile=compile_child,
               link=link_child, root_child=export)
    from w4c1471_grade import grade_replay
    from w4c1471_sampler import replay_generator
    for spec in read(W4 / "PLANT_FREEZE.json")["implementation"]:
        verify(spec | {"path": "scripts/" + Path(spec["path"]).name})
    generator = replay_generator(sampler, LANE1)
    checkpoint("STAGE0_W4_GENERATOR", status="PASS", open_lineage=generator,
               catalogue=catalogue, convention="Emit, advance cyclically, then move.")
    timing = solo(solve_job("replay_legacy", replay["packet"]["path"], root,
                            law="lean", cap=1800, driver="scripts/cl1466_engine.py"))
    summary = grade_replay(replay, WORK / "outputs/replay_legacy.json", timing)
    checkpoint("STAGE0", status="PASS", generator=generator, **summary)


def commit_paths(message, paths):
    assert remaining() > 60
    subprocess.run(["git", "add", "--", *map(str, paths)], check=True)
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True)
    subprocess.run(["git", "diff", "--cached", "--check"], check=True)
    subprocess.run(["git", "commit", "-m", message], check=True)
    return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()


def ensure_committed(path):
    assert subprocess.check_output(["git", "show", f"HEAD:{path}"]) == path.read_bytes()
    return read(path)


def check_job(name, mode, cap, *args):
    path = WORK / "outputs" / f"{name}.json"
    return Job(name, cap, lambda _: [PYTHON, "-B", "scripts/w4c1471_checks.py", mode, *args, path])


def stage1():
    from cl1466_engine import load_case
    from w4c1471_grade import grade_replay
    from w4c1471_inputs import build_root, check_root, load_practice, root_job, root_path

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert read(OUT / "STAGE0_W4_GENERATOR.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="CHECKING_W4")
    pins = read(OUT / "PINS.json")
    race = pins["replay"]
    replay_job = solve_job("replay_w4_dispatch", race["packet"]["path"],
                           WORK / "inputs/replay.root.json", law="L1249", cap=1800)

    def l1249():
        timing = yield replay_job
        result = grade_replay(race, WORK / "outputs/replay_w4_dispatch.json", timing)
        stage0 = read(OUT / "STAGE0.json")
        assert stage0["C1"] == result["C1"]
        return result

    # The single other worker runs the W4 checks in sequence while the
    # unchanged L1249 dispatcher repeats the complete certificate stream.
    build = build_root()
    practice = load_practice(LANE1, W4)
    checkpoint("PRACTICE_INPUTS", status="PINNED", **practice)
    cases = {tag: load_case(row["packet"]["path"]) for tag, row in practice.items()}

    def wide():
        checks = {}
        for tag, case in cases.items():
            child = yield root_job(tag, case)
            assert child["watchdog"] is None
            target = "pilot_en1" if tag == "profile_en1" else tag
            check_root(tag, case, read(practice[target]["answer"]["path"]))
            raw = read(root_path(tag))
            counts = read(str(root_path(tag)) + ".root.json")
            checks[tag] = dict(root=pin(root_path(tag)), child=child,
                               fixed=raw["root_fixed"], final_row_counts=counts["rows"])
        checkpoint("W4_ROOTS", status="PASS", cases=checks, build=build)
        w4 = verify(pins["catalogue"])["path"]
        readiness = (
            check_job("catalogue", "catalogue", 240, w4),
            check_job("toys", "toys", 300, 1471007, 24),
            check_job("row_controls", "controls", 180, practice["pilot_en1"]["packet"]["path"],
                      practice["pilot_en1"]["answer"]["path"], w4),
            check_job("load_profile", "profile", 120, practice["profile_en1"]["packet"]["path"],
                      root_path("profile_en1")),
        )
        for job in readiness:
            timing = yield job
            assert timing["watchdog"] is None
            path = WORK / "outputs" / f"{job.name}.json"
            checks[job.name] = dict(read(path), child=timing, output=pin(path))
            checkpoint(f"CHECK_{job.name.upper()}", **checks[job.name])
            if job.name == "load_profile":
                assert checks[job.name]["rss_bytes"] <= 3.5 * GIB, "Formula exceeds 3.5 GiB at load"
        return checks

    results = supervise(replay=l1249(), checks=wide())
    checkpoint("STAGE1", status="PASS", results=results)
    local = sorted(Path("scripts").glob("w4c1471_*.py"))
    legacy = [Path(item["path"]) for item in pins["sources"] if item["path"].startswith("scripts/")]
    deps = [*legacy, *map(Path, ["scripts/cg1426_pool.py", "scripts/sc1409_sat.py",
            "scripts/sc1409_replay_sat.py", "scripts/sc1409_replay_io.py", "scripts/nm1399_run.py",
            "scripts/mb1405_moves.h", "scripts/mv1401_matching.h", "scripts/lb1394_common.py",
            "scripts/cn1420_stages.py", "scripts/bt1440_run.py", "scripts/fg1389_run.py",
            "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"])]
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_W4_SEARCH",
        implementation=[pin(p) for p in sorted(set(local + deps))],
        upstream_runtime=pins["runtime"], native_w4=build["binary"],
        known=449, pilot_known=511, pilot=["pilot_fi0", "pilot_en1"],
        pilot_rule="At least one C1 >=1007 or both with a legal certificate under 4 GiB.",
        panel_rule="At least 3/4 C1 >=1007, both legal all-nine replays, null with zero certificates.",
        null_recipe="Matched suffix shuffle, preserving all prefixes, multisets and no-double condition.",
        budget_seconds=CAP, limit=LIMIT, max_workers=2,
        allowed_pilot_inputs=pin(OUT / "PRACTICE_INPUTS.json"), exactness=pin(OUT / "STAGE1.json"),
        solver="CaDiCaL 3.0.0 seed 1409 with inherited lazy replay and text blocking",
        selector="Pinned unchanged C1",
    )
    revision = commit_paths("Freeze W4 compact clauses and synthetic validation", [*local, OUT])
    print(f"W4 freeze {revision}", flush=True)


def frozen():
    protocol = ensure_committed(OUT / "FREEZE.json")
    for spec in [*protocol["implementation"], *protocol["upstream_runtime"],
                 protocol["native_w4"], protocol["allowed_pilot_inputs"], protocol["exactness"]]:
        verify(spec)
    return protocol


def seal_runs(label, timings):
    outputs = {}
    for tag, child in timings.items():
        path = WORK / "outputs" / f"{tag}.json"
        outputs[tag] = dict(output=pin(path) if path.exists() else None, child=child)
    checkpoint(label, status="SEALED_BEFORE_GRADING", runs=outputs)
    return outputs


def stage2():
    from cl1466_engine import load_case
    from w4c1471_grade import grade_w4
    from w4c1471_inputs import root_path

    protocol = frozen()
    checkpoint("STAGE2_START", status="PILOT", budget_seconds=CAP, text_limit=LIMIT)
    inputs = read(OUT / "PRACTICE_INPUTS.json")
    roots = read(OUT / "W4_ROOTS.json")["cases"]
    labels = protocol["pilot"]
    tasks = []
    for tag in labels:
        verify(roots[tag]["root"])
        tasks.append(solve_job(tag, verify(inputs[tag]["packet"])["path"], root_path(tag)))
    outputs = seal_runs("PILOT_OUTPUT_SEAL", jobs(*tasks))
    rows = {}
    for tag in labels:
        case = load_case(inputs[tag]["packet"]["path"])
        truth = read(verify(inputs[tag]["answer"])["path"])
        row = outputs[tag]
        if row["output"]:
            verify(row["output"])
        rows[tag] = grade_w4(case, WORK / "outputs" / f"{tag}.json", row["child"], truth)
    go = any(row["pass_98"] for row in rows.values()) or all(
        row["certificates"] for row in rows.values()
    )
    checkpoint("STAGE2", status="GO" if go else "STOP_PILOT", cases=rows, panel_authorized=go)


if __name__ == "__main__":
    setup()
    stage = sys.argv[1]
    if stage == "stage3":
        from w4c1471_panel import stage3
        stage3()
    else:
        {"stage0": stage0, "stage1": stage1, "stage2": stage2}[stage]()
