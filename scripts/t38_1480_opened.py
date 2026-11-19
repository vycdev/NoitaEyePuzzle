"""Keep the stage-2 inputs, C1 decisions and synthetic grades separate."""
import subprocess

from t38_1480_eval import planted_answer
from pf1474_select import select_proved
from t38_1480_run import (CAP, OUT, ROOT, WORK, baseline, checkpoint, children, clean,
                          committed, frontier, git, intake, load, path, pin,
                          regression, remaining, supervise)

OPENED = tuple(f"opened_{case}" for case in baseline.PLANTS)
DEV = tuple(f"dev_{case}" for case in baseline.DEV)
NULLS = ("null_en", "null_fi")
CLOSEOUT = 240
PROOF_MAX = 90 + 3 * 600


def git_run(*args):
    return subprocess.run(("git", "-c", "pack.threads=1", *args), cwd=ROOT, timeout=75, check=True)


def push_main():
    for attempt in range(5):
        result = subprocess.run(("git", "-c", "pack.threads=1", "push", "origin", "main"), capture_output=True,
                                cwd=ROOT, timeout=75, text=True)
        if result.returncode == 0:
            print(result.stderr, flush=True)
            return git("rev-parse", "HEAD").decode().strip()
        if "non-fast-forward" not in result.stderr and "fetch first" not in result.stderr:
            raise RuntimeError(result.stderr)
        git_run("pull", "--rebase", "origin", "main")
    raise RuntimeError("Five pushes collided with concurrent main updates")


def publish(paths, message):
    git_run("add", "--", *(str(path_.relative_to(ROOT)) for path_ in paths))
    subprocess.run(["/Users/vycdev/eyeloop/venv/bin/python", "-B",
                    "scripts/check_artifact_budget.py"], cwd=ROOT, timeout=60, check=True)
    git_run("commit", "-m", message)
    return push_main()


def published(file):
    return committed(file, "HEAD") and committed(file, "origin/main")


def solve_batch(tags, rows, base, binary, flags):
    jobs = [frontier(tag, rows[tag], base, binary=binary, flags=flags) for tag in tags]
    pending = [task for task, _ in jobs if not (task.directory / "child.json").exists()]
    if pending:
        children(*pending)
    ready = []
    for tag, (task, native) in zip(tags, jobs, strict=True):
        child = load(task.directory / "child.json")
        if not child["watchdog"]:
            clean(child)
        pool = baseline.prepare_pool(rows[tag], native, child)
        ready.append((tag, native, child, pool))
    decisions = supervise(*(select_proved(pool, native.parent.parent / "decision")
                            for _, native, _, pool in ready))
    result = {}
    for (tag, native, child, pool), decision in zip(ready, decisions, strict=True):
        raw = load(native) if native.exists() else {}
        sealed = dict(decision=decision, child=child,
                      decision_file=pin(native.parent.parent / "decision/decision.json"),
                      native={key: raw.get(key) for key in (
                          "status", "elapsed_seconds", "expanded", "beam_pruned", "distinct_texts",
                          "scored_enqueues", "first_certificate_seconds")},
                      streams=[pin(file) for file in sorted(native.parent.glob("native.json*"))],
                      readable_pool=sum(item["old4"] >= baseline.FLOOR for item in pool.entries))
        result[tag] = (sealed, pool)
    return result


def verify_opened(tag, row, sealed, pool):
    truth = planted_answer(tag, row)[0] if tag not in NULLS else None
    return baseline.grade_case(sealed, pool, truth)


def totals(graded):
    counts = {group: {selector: sum(baseline.passes(graded[tag], selector)
                                   for tag in tags if tag in graded)
                      for selector in ("C1", "C1_P")} for group, tags in (("opened", OPENED), ("dev", DEV))}
    nulls = {tag: baseline.silent(graded[tag]) and graded[tag]["C1"] is None
             for tag in NULLS if tag in graded}
    return counts, nulls


def toys(binary, flags):
    import f38_1477_toys as prior
    from t38_1480_run import job

    # Reuse the exhaustive physical oracle and downsample recipe exactly.
    prior.WORK = WORK
    read = prior.load
    launch = prior.job
    prior.load = lambda file: {"frontier": pin(binary)} if file.name == "PINS.json" else read(file)
    prior.job = lambda dest, cap, args: job(dest, cap, [*args, *flags])
    try:
        prior.run_toys()
    finally:
        prior.load, prior.job = read, launch


def stage2():
    freeze_file = OUT / "FIX_FREEZE.json"
    freeze = load(freeze_file)
    assert published(freeze_file) and load(OUT / "STAGE1.json")["status"] == "COMMON"
    binary, flags = path(freeze["binary"]), freeze["flags"]
    assert path(freeze["stage1"]) == OUT / "STAGE1.json"
    for spec in [freeze["fixed_source"], freeze["selector"], freeze["selector_root"],
                 freeze["same_intake"], *freeze["implementation"]]:
        path(spec)
    known = intake()
    if not (OUT / "STAGE2_START.json").exists():
        checkpoint("STAGE2_START", freeze=pin(freeze_file))
    cases, dropped = {}, []
    # All four FRESHGATE38 plants and both nulls have priority.
    schedule = [OPENED[:2], OPENED[2:], NULLS, DEV[:2], DEV[2:]]
    for current, tags in enumerate(schedule):
        existing = OUT / f"FIX_BATCH_{current+1}_GRADE.json"
        if existing.exists():
            cases.update(load(existing)["cases"])
            continue
        if current == 4 and remaining() < CAP+3+PROOF_MAX+CLOSEOUT:
            dropped.extend(tags)
            continue
        checkpoint(f"FIX_BATCH_{current+1}_START", cases=tags)
        runs = solve_batch(tags, known, WORK / "fixed", binary, flags)
        checkpoint(f"FIX_BATCH_{current+1}_SEAL", cases={tag: out for tag, (out, _) in runs.items()})
        graded = {tag: verify_opened(tag, known[tag], *run) for tag, run in runs.items()}
        checkpoint(f"FIX_BATCH_{current+1}_GRADE", cases=graded)
        cases.update(graded)
    counts, nulls = totals(cases)
    if not (OUT / "TOYS.json").exists():
        toys(binary, flags)
    checked = None
    if remaining() >= CAP+3+CLOSEOUT:
        checked, = supervise(replay_fixed(binary, flags))
    else:
        dropped.append("7/16 regression")
    success = (all(value["C1_P"] >= 3 for value in counts.values()) and len(nulls) == 2
               and all(nulls.values()) and checked is not None and checked["C1_P"]
               and checked["C1_P"]["correct"] == 1027)
    checkpoint("STAGE2", status="PASS" if success else "FAIL", counts=counts, cases=cases,
               nulls=nulls, regression=checked, dropped=dropped, toys=pin(OUT / "TOYS.json"))


def replay_fixed(binary, flags):
    return regression(binary, WORK / "fixed_regression", identical=False, flags=flags)
