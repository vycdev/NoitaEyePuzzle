"""Validate and run the frozen opening-crib ladder for Separator16."""
from importlib.metadata import version
import os
from random import Random
import secrets
import signal
import subprocess
import sys

from cm1959_intake import OUT, PARENT, WORK, stage, snapshot, paths
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
import mf1956_run as baseline

PILOT = ("EN1", "FI1")
LADDER = (48, 24, 12, 6)
CAP = 600
CONTROLS = ("W4", "L1249", "shuffle", "wrong-crib")
DONORS = {"EN1": "EN2", "FI1": "FI2"}
FREEZE = OUT / "FREEZE.json"
SEEDS = OUT / "FRESH_SEEDS.json"
FRESH = ("fresh-EN1", "fresh-EN2", "fresh-FI1", "fresh-FI2")
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
SOURCE_PLAN = ROOT / "results/recoverafter_1941_20261127/PRACTICE_FREEZE.json"
PARENT_INPUTS = PARENT / "generated"
BASELINE_SOURCE = ("mf1956_model.py", "mf1956_fixed.py", "mf1956_worker.py", "mf1956_toys.py",
                   "mf1956_run.py", "mf1956_intake.py", "sh1723_limit.c", "ft1578_runtime.py",
                   "cd1917_intake.py", "fm1577_common.py", "ra1941_model.py",
                   "cz1759_model.py", "cz1760_packets.py", "ra1941_practice.py",
                   "eg1279_generator.py", "nj1775_model.py", "nj1775_run.py")


def launch(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("No awake time remains to launch the worker")
    cmd = [str(baseline.LAUNCHER), str(5 << 30), str(cap), sys.executable, "-B",
           str(ROOT / "scripts/cm1959_worker.py"), *map(str, args)]
    with log.open("wb") as stream:
        child = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=child, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def run_batch(jobs, deadline):
    baseline.launch = launch
    return baseline.run_batch(jobs, deadline)


def wrong_prefix(target, donor, k, space):
    """Use the donor at the same clock; keep the target's space mask."""
    first_nonspace = next(a for a in donor if a != space)
    previous = first_nonspace
    result = []
    for own, other in zip(target[:k], donor[:k], strict=True):
        if other != space:
            previous = other
        result.append(space if own == space else previous)
    return result


def make_case(directory, tag, kind, k, movement="M0", source=PARENT_INPUTS):
    answer = read(source / f"{tag}-answer.json")
    glyphs = read(source / f"{tag}-{'plant' if kind == 'wrong-crib' else kind}.json")
    sites = answer["sites"]
    plain = answer["plaintext"]
    if kind == "wrong-crib":
        donor = read(PARENT_INPUTS / f"{DONORS[tag]}-answer.json")["plaintext"]
        prefixes = [wrong_prefix(line, other, k, len(sites) - 1)
                    for line, other in zip(plain, donor, strict=True)]
        assert all(p != line[:k] for p, line in zip(prefixes, plain, strict=True))
    else:
        prefixes = [line[:k] if k is not None else line for line in plain]
    move = []
    if movement == "M8":
        row = answer["separator_row"]
        support = [d for d, s in enumerate(row) if d != s]
        seed = baseline.DISCLOSURE_SEED + sum((i + 1) * ord(c) for i, c in enumerate(tag))
        Random(seed).shuffle(support)
        move = [[d, row[d]] for d in sorted(support[:8])]
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "input.json"
    write(path, dict(n=glyphs["n"], width=glyphs["width"], sites=sites, move=move,
                     ciphertext=glyphs["ciphertext"], prefixes=prefixes))
    return path


def spec(label, path, mode, cap=CAP):
    return (label, ("solve", path, mode), path.with_name("worker.log"), cap)


def result(path, process, cap):
    case = read(path)
    status_path = path.with_name("status.json")
    stats = read(status_path) or {}
    witness_path = path.with_name("witnesses.json")
    witnesses = read(witness_path) or []
    state = process.get("watchdog")
    if not state:
        code = process["returncode"]
        if code == -signal.SIGPROF:
            state = "CAPPED"
        elif code != 0 or stats.get("status") not in {"KEY", "KEYLESS", "NO_SECOND", "SECOND_CLASS"}:
            state = "ERROR"
        else:
            state = stats["status"]
    for witness in witnesses:
        baseline.grade_witness(case, witness)
        assert all(p == line[:len(p)] for p, line in
                   zip(case["prefixes"], witness["plaintext"], strict=True))
        if path.with_name("blocked_replay.json").exists():
            assert witness["plaintext"] != read(path.with_name("blocked_replay.json"))
    return dict(status=state, process=process, progress=stats, budget_cpu_seconds=cap,
                input=pin(path), witness_count=len(witnesses),
                witnesses=pin(witness_path) if witnesses else None,
                reencrypted_messages=len(case["ciphertext"]) if witnesses else 0)


def score(row, tag, source, require_exact):
    row.update(correct_characters=None, exact_key=None, read=False, certified_differences=None)
    if not row["witness_count"]:
        return
    found = read(ROOT / row["witnesses"]["path"])[0]
    truth = read(source / f"{tag}-answer.json")
    same = (found["q"] == truth["q"] and found["separator_row"] == truth["separator_row"])
    total = sum(map(len, truth["plaintext"]))
    correct = sum(a == b for x, y in zip(found["plaintext"], truth["plaintext"], strict=True)
                  for a, b in zip(x, y, strict=True))
    passed = correct == total if require_exact else 100 * correct >= 98 * total
    row.update(correct_characters=correct, exact_key=same, read=passed,
               certified_differences=total - correct, total_characters=total)


def validate():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = stage("STAGE1")
    toy_path = OUT / "TOYS.json"
    original = make_case(WORK / "full" / "EN1", "EN1", "plant", None)
    jobs = [("toys", ("toys", toy_path), WORK / "toys.log", 1800),
            spec("full", original, "first")]
    done = run_batch(jobs, end)
    row = result(original, done["full"], CAP)
    score(row, "EN1", PARENT_INPUTS, True)
    toy = read(toy_path) or {}
    ok = (row["status"] == "KEY" and row["read"] and row["exact_key"]
          and done["toys"].get("returncode") == 0 and toy["status"] == "PASS")
    snapshot("STAGE1_VALIDATION", status="PASS" if ok else "FAIL", full_EN1=row,
             toy_process=done["toys"], toys=pin(toy_path) if toy else None)
    assert ok


def git(*arguments):
    return subprocess.check_output(["git", *arguments], cwd=ROOT, text=True, timeout=60).strip()


def committed(path):
    revision = git("log", "-1", "--format=%H", "--", str(path.relative_to(ROOT)))
    assert revision
    assert not git("status", "--porcelain", "--", str(path.relative_to(ROOT)))
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"],
                   cwd=ROOT, check=True, timeout=30)
    return revision


def practice_path(k, tag, kind):
    return WORK / f"K{k:02}" / f"{tag}-{kind}" / "input.json"


def freeze():
    validation = read(OUT / "STAGE1_VALIDATION.json")
    assert validation["status"] == "PASS"
    stage("FREEZE")
    source_files = sorted((ROOT / "scripts").glob("cm1959_*.py"))
    sources = read(SOURCE_PLAN)["book_pins"]
    books = {tag: verify(spec["raw"], PARENT_INPUTS / f"pg{spec['id']}.txt")
             for tag, spec in sources.items()}
    frozen_inputs = {}
    for k in LADDER:
        for tag in PILOT:
            for kind in ("plant", *CONTROLS):
                directory = practice_path(k, tag, kind).parent
                packet = make_case(directory, tag, kind, k)
                frozen_inputs[str(packet.relative_to(ROOT))] = pin(packet)
    diagnostic = make_case(WORK / "M8" / "EN1-plant", "EN1", "plant", 48, "M8")
    frozen_inputs[str(diagnostic.relative_to(ROOT))] = pin(diagnostic)
    write(FREEZE, dict(
        status="FROZEN", model="cm1959-v1", predecessor="2dbc73090",
        source=[pin(p) for p in source_files] + [pin(ROOT / "scripts" / p) for p in BASELINE_SOURCE],
        python=sys.version, python_sat=version("python-sat"), backend="CaDiCaL 1.9.5",
        launcher=pin(baseline.LAUNCHER), frame=pin(FRAME), source_plan=pin(SOURCE_PLAN),
        fresh_books=books, intake=pin(OUT / "STAGE0.json"), practice_inputs=frozen_inputs,
        crib="First k plaintext characters of each of nine reset messages after the frame glyph. "
             "Space counts as a character and shared ciphertext-prefix cells share one named read.",
        rungs=list(LADDER), move_entries=0, labelled_sites=True, budget_cpu_seconds=CAP,
        budget_scope="Whole worker process including construction, bounded by pre-exec ITIMER_PROF; "
                     "wait4 accounting may report a small timer-delivery overrun.",
        max_workers=2, memory_private_bytes=5 << 30,
        pilot="Test EN1 and FI1 at 48. Require exact planted text and all nine messages re-encrypted. "
              "If neither reads, do one EN1 k48 diagnostic with the exact step-1956 M8 disclosure.",
        ladder="Try 24, 12, 6 in order while the preceding rung read at least one plant. "
               "Select the lowest rung with two exact reads.",
        controls="At the selected rung test both sets of saved W4, L1249 and glyph-shuffle controls, "
                 "using the plant prefixes, plus a wrong crib on each original plant. "
                 "For each message use the same-clock nonspace letters from its other same-language "
                 "practice plant, preserving every target space. At a donor space use the last "
                 "donor nonspace, with its first nonspace as the initial fallback. "
                 "Zero witnesses required. A zero-witness CPU cap is quiet with feasibility open.",
        donors=DONORS,
        second="For each selected plant, block the entire first named plaintext and search for another. "
               "Categorize exactly one known class after exhaustion, at least two if a second is "
               "witnessed, or one witnessed with count unresolved at a cap.",
        fresh_labels=list(FRESH),
        seed_draw="Draw four independent 128-bit seeds using secrets.randbits after the pushed "
                  "protocol freeze. Derive source, reader bank and reset/move sub-seeds by SHA-256. "
                  "Commit and push the once-drawn seeds before the pilot. Regenerate the inherited "
                  "practice source law with fresh windows from the four separately pinned editions.",
        fresh_grade="First legal witness, selected and sealed before answer scoring. At least 98% "
                    "exact characters and exact re-encryption of all nine messages. "
                    "Synthetic practice feasibility with a supplied crib.",
    ))


def draw():
    stage("FRESH_SEED_DRAW")
    revision = committed(FREEZE)
    assert not SEEDS.exists()
    write(SEEDS, dict(status="FROZEN_POST_COMMIT_DRAW", protocol_commit=revision, utc=utc(),
                      seeds={tag: f"{secrets.randbits(128):032x}" for tag in FRESH}))


def audit_freeze():
    freeze_rev = committed(FREEZE)
    seed_rev = committed(SEEDS)
    plan = read(FREEZE)
    seeds = read(SEEDS)
    assert seeds["protocol_commit"] == freeze_rev
    for item in [*plan["source"], plan["launcher"], plan["frame"], plan["source_plan"],
                 plan["intake"], *plan["fresh_books"].values(), *plan["practice_inputs"].values()]:
        verify(item)
    assert version("python-sat") == plan["python_sat"] and sys.version == plan["python"]
    snapshot("STAGE1", status="PASS", freeze_commit=freeze_rev, seeds_commit=seed_rev,
             freeze=pin(FREEZE), seeds=pin(SEEDS))
    return plan, freeze_rev


def batch(files, end, mode="first"):
    jobs = [spec(tag, packet, mode) for tag, packet in files.items()]
    finished = run_batch(jobs, end)
    return {tag: result(packet, finished[tag], CAP) for tag, packet in files.items()}


def pilot_rung(k, end):
    stage(f"K{k:02}", deadline=end)
    files = {tag: practice_path(k, tag, "plant") for tag in PILOT}
    rows = batch(files, end)
    for tag, entry in rows.items():
        score(entry, tag, PARENT_INPUTS, True)
    reads = sum(r["read"] for r in rows.values())
    snapshot(f"K{k:02}", status="READ" if reads else "NO_EXACT_READ",
             k=k, move="M0", cases=rows, exact_reads=reads)
    return reads


def controls_and_second(k, end):
    stage("CONTROLS", deadline=end)
    controls = {f"{tag}-{kind}": practice_path(k, tag, kind)
                for tag in PILOT for kind in CONTROLS}
    rows = batch(controls, end)
    quiet = all(row["witness_count"] == 0 and row["status"] in ("KEYLESS", "CAPPED")
                for row in rows.values())
    snapshot("CONTROLS", status="QUIET" if quiet else "CONTROL_FAILURE",
             k=k, cases=rows, quiet=quiet)
    stage("REPLAY_CLASSES", deadline=end)
    selected = read(OUT / f"K{k:02}.json")["cases"]
    files = {}
    for tag, first in selected.items():
        packet = practice_path(k, tag, "plant")
        target = WORK / "second" / tag
        target.mkdir(parents=True, exist_ok=True)
        files[tag] = target / "input.json"
        files[tag].write_bytes(packet.read_bytes())
        found = read(ROOT / first["witnesses"]["path"])[0]["plaintext"]
        write(target / "blocked_replay.json", found)
    classes = batch(files, end, "second")
    for row in classes.values():
        row["known_classes"] = 2 if row["witness_count"] else 1
        row["count_exact"] = row["status"] == "NO_SECOND"
    snapshot("REPLAY_CLASSES", status="COMPLETE", k=k, cases=classes)


def fresh(k, plan, freeze_revision):
    from cm1959_fresh import generate

    end = stage("STAGE4")
    files, answer_dir, records = generate(plan, read(SEEDS)["seeds"], WORK / "fresh", k)
    snapshot("FRESH_DRAWS", status="GENERATED", k=k, protocol_commit=freeze_revision, cases=records)
    rows = batch(files, end)
    snapshot("FRESH_SEALED", status="SEALED_BEFORE_ANSWER_SCORING", cases=rows)
    for tag, row in rows.items():
        score(row, tag, answer_dir, False)
    snapshot("STAGE4", status="COMPLETE", k=k, cases=rows, reads=sum(r["read"] for r in rows.values()),
             planned=4, no_witness_resolved=sum(r["status"] == "KEYLESS" for r in rows.values()))


def experiment():
    plan, revision = audit_freeze()
    end = stage("STAGE2")
    reads = {48: pilot_rung(48, end)}
    if not reads[48]:
        stage("DIAGNOSTIC_M8", deadline=end)
        rows = batch({"EN1": WORK / "M8" / "EN1-plant" / "input.json"}, end)
        score(rows["EN1"], "EN1", PARENT_INPUTS, True)
        snapshot("DIAGNOSTIC_M8", status="COMPLETE", k=48, move="M8", cases=rows)
        snapshot("STAGE2", status="PILOT_STOP", exact_reads=reads)
        snapshot("STAGE3", status="GATED_M0_PILOT")
        snapshot("STAGE4", status="GATED_M0_PILOT", reads=None, planned=4)
        return
    snapshot("STAGE2", status="PASS", exact_reads=reads)
    end = stage("STAGE3")
    for k in LADDER[1:]:
        reads[k] = pilot_rung(k, end)
        if not reads[k]:
            break
    selected = min((k for k, count in reads.items() if count == len(PILOT)), default=None)
    snapshot("LADDER_DECISION", status="SELECTED" if selected is not None else "NO_DUAL_READ",
             exact_reads=reads, k=selected)
    if selected is None:
        snapshot("STAGE3", status="NO_DUAL_READ", exact_reads=reads)
        snapshot("STAGE4", status="GATED_NO_DUAL_READ", reads=None, planned=4)
        return
    controls_and_second(selected, end)
    snapshot("STAGE3", status="COMPLETE", exact_reads=reads, k=selected,
             quiet=read(OUT / "CONTROLS.json")["quiet"])
    fresh(selected, plan, revision)


if __name__ == "__main__":
    environment(WORK)
    paths()
    interruptible()
    action = sys.argv[1]
    try:
        {"validate": validate, "freeze": freeze, "draw": draw, "experiment": experiment}[action]()
    except (OSError, TimeoutError) as error:
        snapshot("STOP", status="STOPPED", action=action, reason=str(error))
        raise
