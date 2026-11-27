"""Supervise the frozen two-worker crib ladder and keep compact receipts."""
from importlib.metadata import version
import secrets
import shutil
import subprocess
import sys

import cm1959_run as prior
import mf1956_run as baseline
from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from jc1962_cases import packet, receipt, score
from jc1962_intake import OUT, WORK, checkpoint, setup, stage

CAP = 900
PILOT = prior.PILOT
LADDER = (48, 24, 12)
FREEZE = OUT / "FREEZE.json"
SEEDS = OUT / "FRESH_SEEDS.json"


def launch(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("No awake time remains to launch a worker")
    cmd = [str(baseline.LAUNCHER), str(5 << 30), str(cap), sys.executable, "-B",
           str(ROOT / "scripts/jc1962_worker.py"), *map(str, args)]
    with log.open("xb") as stream:
        child = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=child, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def batch(files, deadline, mode="first", toy_path=None):
    baseline.launch = launch
    specs = [(tag, ("solve", path, mode), path.with_name("worker.log"), CAP)
             for tag, path in files.items()]
    if toy_path:
        specs.insert(0, ("toys", ("toys", toy_path), WORK / "toys.log", 1800))
    done = baseline.run_batch(specs, deadline)
    return {tag: receipt(path, done[tag], CAP) for tag, path in files.items()}, done.get("toys")


def validate_full():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = stage("STAGE1")
    path = packet(WORK / "validation/full", "EN1", "plant", None)
    rows, _ = batch({"EN1": path}, end)
    row = rows["EN1"]
    score(row, "EN1")
    ok = row["status"] == "KEY" and row["read"] and row["exact_key"]
    checkpoint("VALIDATION_FULL", status="PASS" if ok else "FAIL", case=row)
    assert ok


def validate_rest():
    end = stage("VALIDATION_REST")
    path = packet(WORK / "validation/pinned", "EN1", "plant", 24, pinned=True)
    toy_path = OUT / "TOYS.json"
    rows, process = batch({"EN1": path}, end, toy_path=toy_path)
    row = rows["EN1"]
    score(row, "EN1")
    old = read(prior.OUT / "K24.json")["cases"]["EN1"]
    ok = (row["status"] == "KEY" and row["read"] and row["exact_key"] == old["exact_key"]
          and process["returncode"] == 0 and read(toy_path)["status"] == "PASS")
    checkpoint("STAGE1_VALIDATION", status="PASS" if ok else "FAIL", pinned_EN1=row,
               toys=pin(toy_path) if toy_path.exists() else None, toy_process=process)
    assert ok


def practice(k, tag, kind):
    return WORK / f"K{k:02}" / f"{tag}-{kind}" / "input.json"


def freeze():
    stage("FREEZE")
    for label in ("STAGE0", "VALIDATION_FULL", "STAGE1_VALIDATION"):
        assert read(OUT / f"{label}.json")["status"] == "PASS"
    old = read(prior.FREEZE)
    inputs = {}
    for k in (*LADDER, 96):
        for tag in PILOT if k != 96 else ("EN1",):
            for kind in ("plant", *prior.CONTROLS) if k != 96 else ("plant",):
                path = packet(practice(k, tag, kind).parent, tag, kind, k)
                inputs[f"{k}/{tag}/{kind}"] = pin(path)
    files = sorted((ROOT / "scripts").glob("jc1962_*.py"))
    write(FREEZE, dict(
        status="FROZEN", model="jc1962-v1", law="Separator16",
        source=[pin(path) for path in files] + old["source"],
        python=sys.version, python_sat=version("python-sat"), scipy=version("scipy"),
        launcher=pin(baseline.LAUNCHER), backend="CaDiCaL 1.9.5",
        awake_limit_seconds=12600, worker_cpu_seconds=CAP, memory_private_bytes=5 << 30,
        max_workers=2, practice_inputs=inputs, archived_baseline="e7eb1a621",
        frame=old["frame"], source_plan=old["source_plan"],
        fresh_books=old["fresh_books"], fresh_labels=old["fresh_labels"],
        crib="First k characters per message after the frame. Spaces count. Equal letters share "
             "one site and distinct letters have distinct sites. The supplied space site is the "
             "only labelled position supplied. No move entries supplied.",
        unnamed="Absent ordinary letters have ascending sites by label. Grade using a single "
                "maximum-matching permutation within these letters across all nine messages. "
                "Replay-class blocking uses the partition of unnamed occurrences.",
        ladder=list(LADDER), pilot="48 on EN1 and FI1, both at 900 process CPU seconds. "
               "If zero exact up-to-naming reads, run EN1 only at 96 and close.",
        selection="Continue descending after at least one exact up-to-naming read. Use lowest "
                  "rung with two exact up-to-naming reads for controls, replay search, and fresh tests.",
        controls=old["controls"], donors=old["donors"],
        second="Block the first complete plaintext up to absent-letter permutation. "
               "Exhaustion proves one, a witness proves at least two, and a cap leaves the count open.",
        fresh_grade="Seal all first-witness hashes and dispositions before evaluator scoring. "
                    "Require at least 98% correct after permitted renaming plus all nine exact replays.",
        seed_draw="Draw four independent 128-bit seeds once after the pushed freeze. Push before "
                  "generation. Use the inherited practice source law and separate public editions.",
        scope="Synthetic-only Tier 1 practice evidence. No Eye fitting or Eye gate.",
    ))
    checkpoint("FREEZE_READY", status="FROZEN", protocol=pin(FREEZE))


def draw():
    stage("SEED_DRAW")
    revision = prior.committed(FREEZE)
    assert not SEEDS.exists()
    write(SEEDS, dict(status="DRAWN_AFTER_PUSH", freeze_commit=revision, utc=utc(),
                      seeds={tag: f"{secrets.randbits(128):032x}" for tag in prior.FRESH}))
    checkpoint("SEED_DRAW", status="COMPLETE", seeds=pin(SEEDS))


def audit():
    revision = prior.committed(FREEZE)
    seeds_revision = prior.committed(SEEDS)
    plan, seeds = read(FREEZE), read(SEEDS)
    assert seeds["freeze_commit"] == revision
    for item in [*plan["source"], plan["frame"], plan["source_plan"], plan["launcher"],
                 *plan["fresh_books"].values(), *plan["practice_inputs"].values()]:
        verify(item)
    assert (sys.version, version("python-sat"), version("scipy")) == (
        plan["python"], plan["python_sat"], plan["scipy"])
    checkpoint("STAGE1", status="PASS", freeze_commit=revision, seeds_commit=seeds_revision)
    return plan, seeds


def practice_rung(k, tags):
    end = stage(f"K{k:02}")
    cases, _ = batch({tag: practice(k, tag, "plant") for tag in tags}, end)
    for tag, row in cases.items():
        score(row, tag)
    passed = sum(row["read"] for row in cases.values())
    checkpoint(f"K{k:02}", status="READ" if passed else "NO_EXACT_READ", k=k, reads=passed, cases=cases)
    return passed


def follow_up(k):
    end = stage("CONTROLS")
    files = {f"{tag}-{kind}": practice(k, tag, kind) for tag in PILOT for kind in prior.CONTROLS}
    controls, _ = batch(files, end)
    quiet = all(row["witness_count"] == 0 and row["status"] in {"KEYLESS", "CAPPED"}
                for row in controls.values())
    checkpoint("CONTROLS", status="QUIET" if quiet else "CONTROL_FAILURE", k=k, cases=controls)

    end = stage("REPLAY_CLASSES")
    files = {}
    for tag, row in read(OUT / f"K{k:02}.json")["cases"].items():
        directory = WORK / "second" / tag
        directory.mkdir(parents=True, exist_ok=True)
        files[tag] = directory / "input.json"
        shutil.copyfile(practice(k, tag, "plant"), files[tag])
        found = read(ROOT / row["witnesses"]["path"])[0]
        write(directory / "blocked_replay.json", found["plaintext"])
    classes, _ = batch(files, end, "second")
    for row in classes.values():
        row.update(classes_lower_bound=1 + int(bool(row["witness_count"])),
                   count_exact=row["status"] == "NO_SECOND")
    checkpoint("REPLAY_CLASSES", status="COMPLETE", k=k, cases=classes)
    return quiet


def fresh(k, plan, seeds):
    from jc1962_fresh import generate

    end = stage("STAGE4")
    files, evaluator, draws = generate(plan, seeds["seeds"], WORK / "fresh", k)
    checkpoint("FRESH_DRAWS", status="GENERATED", k=k, cases=draws)
    cases, _ = batch(files, end)
    checkpoint("FRESH_SEALED", status="SEALED_BEFORE_ANSWER_SCORING", k=k,
               cases={tag: {field: row[field] for field in ("input", "status", "witnesses")}
                      for tag, row in cases.items()})
    for tag, row in cases.items():
        score(row, tag, evaluator, threshold=98)
    checkpoint("STAGE4", status="COMPLETE", k=k, reads=sum(row["read"] for row in cases.values()),
               planned=4, cases=cases)


def experiment():
    plan, seeds = audit()
    stage("STAGE2")
    reads = {48: practice_rung(48, PILOT)}
    if not reads[48]:
        result = practice_rung(96, ("EN1",))
        checkpoint("STAGE2", status="PILOT_STOP", reads=reads, diagnostic_reads=result)
        checkpoint("STAGE3", status="GATED_PILOT")
        checkpoint("STAGE4", status="GATED_PILOT", reads=None, planned=4)
        return
    checkpoint("STAGE2", status="PASS", reads=reads)
    stage("STAGE3")
    for k in LADDER[1:]:
        reads[k] = practice_rung(k, PILOT)
        if not reads[k]:
            break
    k = min((k for k, count in reads.items() if count == 2), default=None)
    checkpoint("LADDER_DECISION", status="SELECTED" if k else "NO_DUAL_READ", k=k, reads=reads)
    if not k:
        checkpoint("STAGE3", status="NO_DUAL_READ", reads=reads)
        checkpoint("STAGE4", status="GATED_NO_DUAL_READ", reads=None, planned=4)
        return
    quiet = follow_up(k)
    checkpoint("STAGE3", status="COMPLETE", reads=reads, k=k, controls_quiet=quiet)
    fresh(k, plan, seeds)


if __name__ == "__main__":
    setup()
    action = sys.argv[1]
    try:
        {"validate-full": validate_full, "validate-rest": validate_rest, "freeze": freeze,
         "draw": draw, "experiment": experiment}[action]()
    except (OSError, TimeoutError, AssertionError) as error:
        checkpoint("STOP", status="STOPPED", action=action, reason=repr(error))
        raise
