"""Run the size-supplied diagnostic and its predeclared synthetic follow-up."""
from datetime import datetime
from importlib.metadata import version
from random import SystemRandom
import shutil
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jc1962_cases import absent_letters, replay_class
from jl1966_cases import at_zero, score
import jl1966_run as fixed
import mf1956_run as guard
import ws1993_run as wide


OUT = ROOT / "results/widefix_1995_20261128"
WORK = OUT / "generated"
K = 36
HARD_SECONDS = 10800
CLOSEOUT_RESERVE = 180
ARCHIVES = {"ws1993": wide.OUT, "jl1966": fixed.OUT}
DONE = {"KEY", "KEYLESS", "CAPPED"}
DEV = {tag: spec["m"] for tag, spec in wide.DEV.items() if spec["m"] != 16}
KINDS = ("", "-W4", "-shuffle")


def checkpoint(label, status, **fields):
    start = read(OUT / "START.json")
    row = dict(status=status, utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{label}.json", row)
    print(label, status, row["awake_seconds"], flush=True)
    return row


def stage(label):
    start = read(OUT / "START.json")
    deadline = start["start_awake"] + HARD_SECONDS - CLOSEOUT_RESERVE
    checkpoint(f"{label}_START", "RUNNING", deadline_awake=deadline)
    free_disk()
    if awake() >= deadline:
        raise TimeoutError(f"Awake limit reached before {label}")
    return deadline


def build_dir(solver):
    return WORK / solver


def compile_archives():
    built = {}
    for solver, archive in ARCHIVES.items():
        frozen = read(archive / "FREEZE.json")
        for spec in frozen["source"]:
            verify(spec)
        assert (sys.version, version("python-sat"), version("scipy"), fixed.compiler_version()) == (
            frozen["python"], frozen["python_sat"], frozen["scipy"], frozen["compiler"])
        folder = build_dir(solver)
        folder.mkdir(exist_ok=True)
        launcher = folder / f"{solver}_limit"
        library = folder / "mf1956_vm.dylib"
        old_library = archive / "generated" / library.name
        subprocess.run(["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(launcher)],
                       check=True, timeout=60)
        subprocess.run(["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_limit.c",
                        f"-Wl,-install_name,{old_library}", "-o", str(library)], check=True, timeout=60)
        built[solver] = dict(launcher=verify(frozen["launcher"], launcher),
                             guard_library=verify(frozen.get("guard_library") or pin(old_library), library),
                             freeze=pin(archive / "FREEZE.json"), source_count=len(frozen["source"]))
    return built


def launch(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("Awake limit reached before launching a reader")
    solver, path = args
    folder = build_dir(solver)
    cmd = [str(folder / f"{solver}_limit"), str(5 << 30), str(cap), sys.executable, "-B",
           str(ROOT / "scripts/wf1995_worker.py"), solver, str(path), str(folder)]
    with log.open("xb") as stream:
        process = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=process, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def run_paths(jobs, deadline, cap, solver):
    guard.launch = launch
    raw = guard.run_batch([(tag, (solver, path), path.with_name("worker.log"), cap)
                           for tag, path in jobs.items()], deadline)
    rows = {}
    for tag, path in jobs.items():
        process = raw[tag]
        row = (wide.wide_receipt(path, process) if solver == "ws1993" and cap == wide.CAP
               else fixed.receipt(path, process, cap))
        row["first_key_cpu_seconds"] = read(path.with_name("first_key_cpu.json")) if row["witness_count"] else None
        if row["witness_count"]:
            assert row["first_key_cpu_seconds"] is not None and row["reencrypted_messages"] == 9
        rows[tag] = row
    return rows


def panel_jobs(plants):
    return {tag + kind: tag for kind in KINDS for tag in plants}


def packet(path, source, width):
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, dict(read(source), width=width))
    return path


def intake(start_utc=None):
    if not (OUT / "START.json").exists():
        start_utc = start_utc or utc()
        write(OUT / "START.json", dict(start_utc=start_utc,
              start_awake=awake() - (time.time() - datetime.fromisoformat(start_utc).timestamp()),
              hard_awake_seconds=HARD_SECONDS, meter="macOS CLOCK_UPTIME_RAW anchored to intake UTC",
              free_bytes=shutil.disk_usage(ROOT).free, revision=fixed.git("rev-parse", "HEAD").decode().strip()))
    end = stage("STAGE0")
    builds = compile_archives()
    layouts = {}
    for solver in ARCHIVES:
        jobs = {}
        for kind in ("plant", "W4"):
            path = fixed.frozen_packet(WORK / "intake" / solver / kind, K, "FI1", kind)
            if solver == "ws1993":
                write(path, dict(read(path), width=[2, 35]))
            jobs[kind] = path
        layouts[solver] = jobs
    archive = {
        "ws1993": read(wide.OUT / "STAGE1.json")["cases"]["FI1-wide"],
        "jl1966": read(fixed.OUT / "K36_v2.json")["cases"]["FI1"],
    }
    runs = {}
    for solver, jobs in layouts.items():
        rows = run_paths(jobs, end, 900, solver)
        plant = rows["plant"]
        expected = read(ROOT / verify(archive[solver]["witnesses"])["path"])[0]
        actual = read(ROOT / plant["witnesses"]["path"])[0] if plant["witness_count"] else None
        unnamed = absent_letters(at_zero(read(jobs["plant"])))
        plant["same_canonical_key"] = actual == expected
        plant["same_replay_class"] = (
            actual is not None and replay_class(actual["plaintext"], unnamed)
            == replay_class(expected["plaintext"], unnamed)
        )
        runs[solver] = rows
    passed = all(rows["plant"]["status"] == "KEY" and rows["plant"]["same_replay_class"]
                 and rows["plant"]["reencrypted_messages"] == 9
                 and rows["W4"]["status"] == "KEYLESS" and not rows["W4"]["witness_count"]
                 for rows in runs.values())
    checkpoint("STAGE0", "PASS" if passed else "FAIL", builds=builds, cases=runs)


def freeze():
    stage("FREEZE")
    intake_path = OUT / "STAGE0.json"
    intake_result = read(intake_path)
    assert intake_result["status"] == "PASS"
    old_plan = read(wide.OUT / "FREEZE.json")
    archive_path = wide.OUT / "DEV_PACKETS.json"
    archive = read(archive_path)
    assert archive["k"] == K
    for tag in panel_jobs(DEV):
        verify(archive["files"][tag])
    for spec in (old_plan["frame"], old_plan["source_plan"], *old_plan["books"].values()):
        verify(spec)
    plan = dict(
        stage0=pin(intake_path),
        sources=[pin(ROOT / "scripts" / f"wf1995_{part}.py") for part in ("run", "worker")],
        inherited_freezes={solver: row["freeze"] for solver, row in intake_result["builds"].items()},
        builds=intake_result["builds"],
        archived_dev=pin(archive_path),
        archived_wide_results=pin(wide.OUT / "STAGE2.json"),
        archived_fresh_results=pin(fixed.OUT / "STAGE4.json"),
        k=K, named_letters=0, max_workers=2, hard_awake_seconds=HARD_SECONDS,
        closeout_reserve_seconds=CLOSEOUT_RESERVE, private_bytes_per_worker=5 << 30,
        frame=old_plan["frame"], source_plan=old_plan["source_plan"], books=old_plan["books"],
        support_bounds=old_plan["support_bounds"], sizes=old_plan["support_sizes"],
        archived_costs=old_plan["budget"],
        stage1=dict(reader="ws1993-v1", plant_sizes=DEV, cap_cpu_seconds=900,
                    controls_per_plant=["W4", "shuffle"],
                    branch_rule="A if at least two plants read. B otherwise. Any verified control key fails the control check."),
        stage2A=dict(reader="mr1995-v1 using ws1993-v1", projection_limit_cpu_seconds=2400,
                     projection="34 times the median Stage 1 first-key CPU seconds for reads, times two",
                     slices="Ascending fixed-size bit cost in each round. Double the per-size CPU ceiling each round.",
                     cap_cpu_seconds=2400, samples=4, gate_min_reads=3,
                     size_draw="Uniformly draw from 2 through 35 excluding 16, with the dedicated size subseed.",
                     oracle="At least twelve finite toys, agreeing exactly with the free-size legal key set. "
                            "Kill and resume must preserve the verdict stream."),
        stage2B=dict(reader="jc1966-v2", size=16, cap_cpu_seconds=1800,
                     report_at_cpu_seconds=[900, 1800], prior_fresh_reads_at_900=3, samples=4),
        fresh="Use one fresh 128-bit seed per edition EN1, EN2, FI1 and FI2. Push the draw "
              "before generation. Use the step-1966 public books and source/key samplers, plus "
              "step-1993 matched W4 and glyph-shuffle controls for each plant. No redraws. "
              "Retain adjacent repeats allowed by the model.",
        scoring="Seal first witness hashes and statuses before opening evaluator files. A read "
                "requires at least 98% correct characters after one shared crib-anchored renaming "
                "and exact physical re-encryption of all nine messages under a legal key. Report "
                "exact agreement separately. Any valid control key fails. Keyless timeouts "
                "are unresolved. A failed worker is an incomplete case.",
        timing="Sample process CPU seconds immediately when the solver hands off its first full "
               "witness. Record kernel-accounted worker CPU separately. All case ceilings are CPU time.",
        scope="Synthetic puzzle practice only. No Eye input or actual-input authorization.")
    write(OUT / "FREEZE.json", plan)
    checkpoint("FREEZE_READY", "READY_TO_PUSH", protocol=pin(OUT / "FREEZE.json"))


def protocol():
    path = OUT / "FREEZE.json"
    revision = wide.require_pushed(path)
    plan = read(path)
    for spec in [*plan["sources"], *plan["inherited_freezes"].values(), *plan["books"].values(),
                 plan["stage0"], plan["archived_dev"], plan["archived_wide_results"],
                 plan["archived_fresh_results"], plan["archived_costs"], plan["frame"], plan["source_plan"]]:
        verify(spec)
    for build in plan["builds"].values():
        for part in ("launcher", "guard_library"):
            verify(build[part])
    return plan, revision


def seal(label, rows):
    checkpoint(f"{label}_SEALED", "SEALED_BEFORE_SCORING", cases={
        tag: {field: row[field] for field in ("status", "input", "witnesses",
                                             "first_key_cpu_seconds", "reencrypted_messages")}
        for tag, row in rows.items()
    })


def grade(rows, plants, answers):
    for tag in plants:
        row = rows[tag]
        score(row, tag, answers, threshold=98)
        row["same_replay_class"] = (row["correct_characters"] == row["total_characters"]
                                    if row["witness_count"] else None)


def control_summary(rows, plants):
    controls = [row for tag, row in rows.items() if tag not in plants]
    return dict(cases=len(controls), keys=sum(row["witness_count"] for row in controls),
                proved_keyless=sum(row["status"] == "KEYLESS" for row in controls),
                capped=sum(row["status"] == "CAPPED" for row in controls),
                cpu_seconds=round(sum(row["process"].get("process_cpu_seconds", 0) for row in controls), 6))


def diagnostic():
    end = stage("STAGE1")
    plan, revision = protocol()
    archived = read(ROOT / plan["archived_dev"]["path"])
    prior = read(ROOT / plan["archived_wide_results"]["path"])["cases"]
    sizes = plan["stage1"]["plant_sizes"]
    paths = {
        tag: packet(WORK / "size-supplied" / tag / "input.json",
                    ROOT / verify(archived["files"][tag])["path"], [sizes[plant]] * 2)
        for tag, plant in panel_jobs(sizes).items()
    }
    rows = run_paths(paths, end, plan["stage1"]["cap_cpu_seconds"], "ws1993")
    seal("STAGE1", rows)
    for tag in sizes:
        verify(archived["answer_pins"][tag])
    evaluator = (ROOT / next(iter(archived["answer_pins"].values()))["path"]).parent
    grade(rows, sizes, evaluator)
    for tag, m in sizes.items():
        rows[tag].update(planted_m=m, withheld_status=prior[tag]["status"],
                         withheld_cpu_seconds=prior[tag]["process"]["process_cpu_seconds"])
    reads = sum(rows[tag]["read"] for tag in sizes)
    controls = control_summary(rows, sizes)
    complete = all(row["status"] in DONE for row in rows.values())
    branch = ("A" if reads >= 2 else "B") if complete else None
    checkpoint("STAGE1", ("CONTROL_FAILURE" if controls["keys"] else "COMPLETE")
               if complete else "INCOMPLETE", freeze_commit=revision, branch=branch,
               reads=reads, controls=controls, cases=rows,
               plant_cpu_seconds=round(sum(rows[tag]["process"].get("process_cpu_seconds", 0)
                                           for tag in sizes), 6))


def draw(branch):
    stage(f"STAGE2{branch}_DRAW")
    plan, revision = protocol()
    choice_path = OUT / "STAGE1.json"
    assert read(choice_path)["branch"] == branch and branch in ("A", "B")
    path = OUT / "FRESH_SEEDS.json"
    assert not path.exists(), "The one-time fresh seeds already exist"
    rng = SystemRandom()
    draws = {f"fresh-{edition}": dict(edition=edition, seed=f"{rng.getrandbits(128):032x}", controls=True)
             for edition in ("EN1", "EN2", "FI1", "FI2")}
    if branch == "B":
        for spec in draws.values():
            spec["m"] = plan["stage2B"]["size"]
    write(path, dict(branch=branch, freeze_commit=revision, stage1=pin(choice_path),
                     draws=draws, utc=utc()))
    checkpoint(f"STAGE2{branch}_DRAW", "READY_TO_PUSH", seeds=pin(path))


def fresh_inputs(plan, revision, branch):
    from ws1993_cases import generate

    seed_path = OUT / "FRESH_SEEDS.json"
    seed_commit = wide.require_pushed(seed_path)
    choice_commit = wide.require_pushed(OUT / "STAGE1.json")
    seeds = read(seed_path)
    verify(seeds["stage1"])
    assert seeds["freeze_commit"] == revision and seeds["branch"] == branch
    draws = seeds["draws"]
    if branch == "A":
        from random import Random

        from jc1962_fresh import subseed

        allowed = [m for m in plan["sizes"] if m != 16]
        for spec in draws.values():
            spec["m"] = Random(subseed(spec["seed"], "size")).choice(allowed)
    source_paths, evaluator, records = generate(plan, draws, WORK / "fresh-generated", K)
    paths = source_paths
    if branch == "B":
        paths = {tag: packet(WORK / "fresh-solver" / tag / "input.json", source,
                             plan["stage2B"]["size"]) for tag, source in source_paths.items()}
    checkpoint(f"STAGE2{branch}_PACKETS", "GENERATED", seed_commit=seed_commit,
               branch_commit=choice_commit, cases={tag: pin(path) for tag, path in paths.items()},
               plants=records)
    return draws, paths, evaluator, records, seed_commit


def replicate():
    end = stage("STAGE2B")
    plan, revision = protocol()
    draws, paths, evaluator, records, seed_commit = fresh_inputs(plan, revision, "B")
    cap = plan["stage2B"]["cap_cpu_seconds"]
    rows = run_paths({tag: paths[tag] for tag in panel_jobs(draws)}, end, cap, "jl1966")
    seal("STAGE2B", rows)
    grade(rows, draws, evaluator)
    controls = control_summary(rows, draws)
    counts = {}
    for cutoff in plan["stage2B"]["report_at_cpu_seconds"]:
        counts[cutoff] = {lang: sum(rows[tag]["read"] and rows[tag]["first_key_cpu_seconds"] <= cutoff
                                  for tag, spec in draws.items() if spec["edition"].startswith(lang))
                          for lang in ("EN", "FI")}
        counts[cutoff]["total"] = sum(counts[cutoff].values())
    complete = all(row["status"] in DONE for row in rows.values())
    checkpoint("STAGE2B", ("CONTROL_FAILURE" if controls["keys"] else "COMPLETE")
               if complete else "INCOMPLETE", cases=rows, plants=records, counts=counts,
               seed_commit=seed_commit, controls=controls,
               plant_cpu_seconds=round(sum(rows[tag]["process"].get("process_cpu_seconds", 0)
                                           for tag in draws), 6))


def main():
    environment(WORK / "tmp")
    interruptible()
    action, *args = sys.argv[1:]
    try:
        globals()[action](*args)
    except (OSError, AssertionError, ValueError, subprocess.SubprocessError) as err:
        checkpoint(action.upper() + "_ERROR", "STOPPED", reason=repr(err))
        raise


if __name__ == "__main__":
    main()
