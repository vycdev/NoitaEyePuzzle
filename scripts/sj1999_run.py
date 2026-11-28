"""Run the synthetic 36-cell replication and timed seed comparison."""
from datetime import datetime
from importlib.metadata import version
from pathlib import Path
from random import SystemRandom
import shutil
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jc1962_cases import absent_letters, replay_class
from jl1966_cases import at_zero, score
import jl1966_run as archived
import mf1956_run as guard

OUT = ROOT / "results/seedjoin_1999_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"
LAUNCHER = BUILD / "jl1966_limit"
HARD_SECONDS = 10800
K = 36
DEV = "1993-EN1-m16"
LONG = 1800
SHORT = 450
FINAL = {"KEY", "KEYLESS", "CAPPED"}


def checkpoint(name, status, **details):
    row = dict(status=status, utc=utc(), free_bytes=shutil.disk_usage(ROOT).free,
               awake_seconds=round(awake() - read(OUT / "START.json")["start_awake"], 3), **details)
    write(OUT / f"{name}.json", row)
    print(name, status, row["awake_seconds"], flush=True)
    return row


def stage(name):
    deadline = read(OUT / "START.json")["start_awake"] + HARD_SECONDS - 120
    checkpoint(f"{name}_START", "RUNNING", deadline_awake=deadline)
    free_disk()
    if awake() >= deadline:
        raise TimeoutError(f"Awake deadline reached before {name}")
    return deadline


def launch(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("Awake deadline reached before solver launch")
    command = [str(LAUNCHER), str(5 << 30), str(cap), sys.executable, "-B",
               str(ROOT / "scripts/sj1999_worker.py"), *map(str, args)]
    with log.open("xb") as stream:
        child = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=child, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def run_jobs(jobs, deadline):
    guard.launch = launch
    specs = [(label, (path, BUILD, seed), path.with_name("worker.log"), cap)
             for label, (path, seed, cap) in jobs.items()]
    processes = guard.run_batch(specs, deadline)
    rows = {}
    for label, (path, seed, cap) in jobs.items():
        row = archived.receipt(path, processes[label], cap)
        first = read(path.with_name("first_key_cpu.json")) if row["witness_count"] else None
        row.update(seed=seed, first_key_cpu_seconds=first)
        if row["witness_count"]:
            assert row["witness_count"] == 1 and first is not None and row["reencrypted_messages"] == 9
        rows[label] = row
    return rows


def rebuild():
    base = read(archived.FREEZE)
    for spec in [*base["source"], base["practice_packets"]]:
        verify(spec)
    assert (sys.version, version("python-sat"), version("scipy"), archived.compiler_version()) == (
        base["python"], base["python_sat"], base["scipy"], base["compiler"])
    BUILD.mkdir(exist_ok=True)
    library = BUILD / "mf1956_vm.dylib"
    archive_library = archived.WORK / library.name
    for cmd in (
        ["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(LAUNCHER)],
        ["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_limit.c",
         f"-Wl,-install_name,{archive_library}", "-o", str(library)],
    ):
        subprocess.run(cmd, check=True, timeout=60)
    guard_pin = read(ROOT / "results/widefix_1995_20261128/STAGE0.json")["builds"]["jl1966"]["guard_library"]
    return dict(base=pin(archived.FREEZE), launcher=verify(base["launcher"], LAUNCHER),
                guard=verify(guard_pin, library), source_count=len(base["source"]))


def intake(start_utc):
    elapsed = time.time() - datetime.fromisoformat(start_utc).timestamp()
    write(OUT / "START.json", dict(utc=start_utc, start_awake=awake() - elapsed,
          hard_awake_seconds=HARD_SECONDS, meter="macOS CLOCK_UPTIME_RAW",
          free_bytes=shutil.disk_usage(ROOT).free, head=archived.git("rev-parse", "HEAD").decode().strip()))
    try:
        deadline = stage("STAGE0")
        build = rebuild()
        jobs = {kind: (archived.frozen_packet(WORK / "intake" / kind, K, "FI1", kind), 0, 900)
                for kind in ("plant", "W4")}
        cases = run_jobs(jobs, deadline)
        witness_ref = archived.OUT / "K36_v2.json"
        expected_pin = read(witness_ref)["cases"]["FI1"]["witnesses"]
        expected = read(ROOT / verify(expected_pin)["path"])[0]
        plant = cases["plant"]
        actual = read(ROOT / plant["witnesses"]["path"])[0] if plant["witness_count"] else None
        absent = absent_letters(at_zero(read(jobs["plant"][0])))
        same_class = actual is not None and replay_class(actual["plaintext"], absent) == replay_class(
            expected["plaintext"], absent)
        byte_identical = actual is not None and plant["witnesses"]["sha256"] == expected_pin["sha256"]
        passed = (same_class and byte_identical and plant["status"] == "KEY"
                  and plant["reencrypted_messages"] == 9 and cases["W4"]["status"] == "KEYLESS"
                  and not cases["W4"]["witness_count"])
        checkpoint("STAGE0", "PASS" if passed else "FAIL", build=build, cases=cases,
                   archived_witness=expected_pin, same_key_class=same_class and actual == expected,
                   same_witness_bytes=byte_identical)
    except Exception as error:
        checkpoint("STAGE0", "FAIL", error=repr(error))
        raise
    if not passed:
        raise SystemExit(1)


def freeze():
    from sj1999_cases import BOOKS, CONTROL_SOURCES, book_plan
    from sj1999_seed import PHASE_FLIP_DENOMINATOR, SEEDS
    import pysolvers

    stage("STAGE1")
    intake_row = read(OUT / "STAGE0.json")
    assert intake_row["status"] == "PASS"
    oracle = read(OUT / "ORACLE.json")
    assert oracle["status"] == "PASS" and len(oracle["cases"]) >= 12
    target = OUT / "FREEZE.json"
    assert not target.exists()
    base = read(archived.FREEZE)
    books = book_plan(WORK / "books")
    prior_ids = {int(Path(spec["path"]).stem.removeprefix("pg")) for spec in base["fresh_books"].values()}
    assert all(book["id"] not in prior_ids for book in books.values())
    rng = SystemRandom()
    draws = {tag: dict(edition=tag, m=16, seed=f"{rng.getrandbits(128):032x}",
                       controls=tag in CONTROL_SOURCES) for tag in BOOKS}
    prior = ROOT / "results/widesep_1993_20261128/DEV_PACKETS.json"
    dev = read(prior)
    dev_input = dev["files"]["EN1-m16-fixed"]
    verify(dev_input)
    sources = {item["path"]: item for item in base["source"]}
    for filename in [
        "sj1999_run.py", "sj1999_cases.py", "sj1999_seed.py", "sj1999_worker.py",
        "sj1999_oracle.py", "ws1993_cases.py", "eg1279_generator.py", "nj1775_run.py",
        "ra1941_practice.py", "ra1941_model.py", "cz1760_packets.py",
    ]:
        path = ROOT / "scripts" / filename
        spec = pin(path)
        sources[spec["path"]] = spec
    plan = dict(
        version="sj1999-v1", baseline="jc1966-v2", k=K, alphabet="unlabelled equality tokens and spaces",
        known_letter_identities=0, key_components_supplied=0, support_bounds=[16, 16],
        frame=base["frame"], source=[sources[k] for k in sorted(sources)],
        build=intake_row["build"], python=base["python"], python_sat=base["python_sat"],
        scipy=base["scipy"], compiler=base["compiler"], backend=base["backend"],
        backend_binary=pin(Path(pysolvers.__file__)), oracle=pin(OUT / "ORACLE.json"),
        notes_1966=pin(ROOT / "notes/JOINLOW_20261128.md"),
        book_sampling="Eight distinct held-out editions. Same normalized middle-half practice-tree "
                      "source and separated reader, reset and Separator16 move samplers as step 1966.",
        books=books, plants=draws,
        dev=dict(label=DEV, receipt=pin(prior), packet=dev_input, answer=dev["answer_pins"]["EN1-m16"]),
        seeds=SEEDS, seed_policy="0 calls the original worker with default options. 1–3 set the native "
                                 "CaDiCaL seed and prefer negative initial phases for a deterministic "
                                 "1-in-8 draw of existing variables, preserving the original explicit phases.",
        phase_flip_denominator=PHASE_FLIP_DENOMINATOR,
        controls=dict(sources=CONTROL_SOURCES, kinds=["W4", "shuffle"], policy="Same W4 reset, readers "
                      "and text. Matched glyph shuffle preserves shared opening tree, 120 locked cells, "
                      "per-message glyph counts and adjacent repeat counts. All four used for every seed."),
        fresh_order=[f"{language}{i}" for i in range(1, 5) for language in ("EN", "FI")],
        budget=dict(seed0_cpu=LONG, seed0_rungs=[900, LONG], other_seed_cpu=SHORT,
                    portfolio_rungs=[225, SHORT], workers=2, hard_awake_seconds=HARD_SECONDS,
                    private_vm_bytes=5 << 30, deadline_closeout_reserve_seconds=120),
        read_rule="Count the first legal key only after exact independent re-encryption of all nine "
                  "messages. After sealing, report exact and >=98% recoveries under one shared "
                  "crib-anchored renaming with the renamed key replayed as well.",
        robust_rule="At least 3/4 at 1800 CPU seconds in each language with no control keys.",
        portfolio_rule="Run seeds 1–3 on every fresh seed-0 cap and the archived paired English m=16 "
                       "deck. Run seed 0 on that deck for 1800 seconds. Use seed-0 time from the "
                       "long run at both short rungs. Helps if the 450-second arms rescue at least "
                       "half of the seed-0 caps in this panel (including the dev deck if it caps), "
                       "with all controls proved keyless. Also show fresh-only rescues. If there "
                       "are no seed-0 caps, the improvement rule is inapplicable.",
        scope="Synthetic practice only. The result is a budget comparison, with zero owner-gate credit.",
    )
    write(target, plan)
    checkpoint("STAGE1", "FROZEN", protocol=pin(target), oracle=plan["oracle"])


def pushed_plan():
    target = OUT / "FREEZE.json"
    rel = str(target.relative_to(ROOT))
    assert archived.git("show", f"origin/main:{rel}") == target.read_bytes()
    revision = archived.git("log", "-1", "--format=%H", "origin/main", "--", rel).decode().strip()
    plan = read(target)
    for spec in [*plan["source"], plan["frame"], plan["backend_binary"], plan["oracle"],
                 plan["build"]["launcher"], plan["build"]["guard"], plan["dev"]["packet"]]:
        verify(spec)
    assert (sys.version, version("python-sat"), version("scipy"), archived.compiler_version()) == (
        plan["python"], plan["python_sat"], plan["scipy"], plan["compiler"])
    return plan, revision


def copied_packet(folder, packet):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "input.json"
    write(path, packet)
    return path


def cpu(rows):
    return round(sum(row["process"].get("process_cpu_seconds", 0) for row in rows), 6)


def read_by(row, time_limit):
    return bool(row["witness_count"] and row["first_key_cpu_seconds"] <= time_limit)


def counts(rows, order, time_limit):
    return {lang: sum(read_by(rows[tag], time_limit) for tag in order if tag.startswith(lang))
            for lang in ("EN", "FI")}


def control_tally(rows):
    return dict(calls=len(rows), keys=sum(row["witness_count"] for row in rows),
                proved_keyless=sum(row["status"] == "KEYLESS" for row in rows),
                unresolved=sum(row["status"] not in {"KEY", "KEYLESS"} for row in rows))


def fresh():
    from sj1999_cases import generate

    deadline = stage("STAGE2")
    plan, revision = pushed_plan()
    assert not (OUT / "FRESH_PACKETS.json").exists()
    paths, evaluator, draws, packets = generate(plan, WORK / "fresh")
    write(OUT / "FRESH_PACKETS.json", packets)
    checkpoint("FRESH_DRAWS", "GENERATED", freeze_commit=revision, draws=draws,
               inputs={k: pin(v) for k, v in paths.items()}, packet_bundle=pin(OUT / "FRESH_PACKETS.json"))
    order = plan["fresh_order"]
    controls = [f"{source}-{kind}" for source in plan["controls"]["sources"]
                for kind in plan["controls"]["kinds"]]
    cases = run_jobs({tag: (paths[tag], 0, LONG) for tag in [*controls, *order]}, deadline)
    tallies = {str(limit): counts(cases, order, limit) for limit in (900, LONG)}
    nulls = control_tally([cases[tag] for tag in controls])
    completed = all(row["status"] in FINAL for row in cases.values())
    robust = min(tallies[str(LONG)].values()) >= 3 and not nulls["keys"]
    checkpoint("STAGE2", "COMPLETE" if completed else "PARTIAL", freeze_commit=revision,
               answer_directory=str(evaluator.relative_to(ROOT)), cases=cases, control_tags=controls,
               controls=nulls, reads=tallies, robust=robust if completed else None,
               cpu_seconds=cpu(cases.values()), sealed_before_answer_grading=True)


def portfolio():
    deadline = stage("STAGE3")
    plan, revision = pushed_plan()
    panel = read(OUT / "STAGE2.json")
    assert panel["freeze_commit"] == revision
    cases = panel["cases"]
    fresh_capped = [tag for tag in plan["fresh_order"] if cases[tag]["status"] == "CAPPED"]
    tags = [*fresh_capped, DEV]
    dev_packet = read(ROOT / plan["dev"]["packet"]["path"])
    assert dev_packet["width"] == 16
    packets = read(OUT / "FRESH_PACKETS.json") | {DEV: dev_packet}
    jobs = {}

    def add(tag, seed, cap):
        label = f"{tag}-s{seed}"
        path = copied_packet(WORK / "portfolio" / label, packets[tag])
        jobs[label] = (path, seed, cap)

    for seed in plan["seeds"][1:]:
        for tag in panel["control_tags"]:
            add(tag, seed, SHORT)
    add(DEV, 0, LONG)
    for seed in plan["seeds"][1:]:
        for tag in tags:
            add(tag, seed, SHORT)
    trials = run_jobs(jobs, deadline)
    per_deck = {tag: [trials[f"{tag}-s0"] if tag == DEV else cases[tag],
                      *(trials[f"{tag}-s{seed}"] for seed in plan["seeds"][1:])] for tag in tags}
    nulls = control_tally([cases[tag] for tag in panel["control_tags"]] +
                         [trials[f"{tag}-s{seed}"] for tag in panel["control_tags"]
                          for seed in plan["seeds"][1:]])
    capped = [tag for tag, runs in per_deck.items() if runs[0]["status"] == "CAPPED"]
    rungs = {str(limit): {tag: any(read_by(row, limit) for row in runs)
                          for tag, runs in per_deck.items()} for limit in (225, SHORT)}
    rescued = [tag for tag in capped if rungs[str(SHORT)][tag]]
    completed = (panel["status"] == "COMPLETE" and
                 all(row["status"] in FINAL for row in trials.values()))
    if nulls["keys"]:
        verdict = "FAIL_CONTROL_KEY"
    elif not completed or nulls["unresolved"]:
        verdict = "UNRESOLVED"
    elif not capped:
        verdict = "NO_CAPS"
    else:
        verdict = "HELPS" if 2 * len(rescued) >= len(capped) else "DOES_NOT_HELP"
    checkpoint("STAGE3", "COMPLETE" if completed else "PARTIAL", freeze_commit=revision,
               fresh_seed0_caps=fresh_capped, all_seed0_caps=capped, trials=trials, per_deck=per_deck,
               controls=nulls, rungs=rungs, rescued=rescued, verdict=verdict,
               cpu_seconds=cpu(trials.values()), sealed_before_answer_grading=True)


def grade():
    stage("GRADE")
    plan, revision = pushed_plan()
    panel, rotation = (read(OUT / f"STAGE{n}.json") for n in (2, 3))
    assert all(row["freeze_commit"] == revision and row["sealed_before_answer_grading"]
               for row in (panel, rotation))
    answer_dir = ROOT / panel["answer_directory"]
    draws = read(OUT / "FRESH_DRAWS.json")["draws"]
    fresh_grades, rotation_grades = {}, {}
    for tag in plan["fresh_order"]:
        verify(draws[tag]["answer"], answer_dir / f"{tag}-answer.json")
        row = panel["cases"][tag]
        score(row, tag, answer_dir, threshold=98)
        fresh_grades[tag] = row
    devdir = WORK / "dev-evaluator"
    devdir.mkdir(exist_ok=True)
    dev_spec = plan["dev"]["answer"]
    dev_answer = devdir / f"{DEV}-answer.json"
    shutil.copyfile(ROOT / verify(dev_spec)["path"], dev_answer)
    verify(dev_spec, dev_answer)
    for tag, rows in rotation["per_deck"].items():
        for row in rows:
            score(row, tag, devdir if tag == DEV else answer_dir, threshold=98)
        rotation_grades[tag] = rows
    checkpoint("GRADE", "COMPLETE", seed0_seal=pin(OUT / "STAGE2.json"),
               portfolio_seal=pin(OUT / "STAGE3.json"), fresh=fresh_grades,
               portfolio=rotation_grades)


def main():
    environment(WORK)
    interruptible()
    action, *args = sys.argv[1:]
    actions = dict(intake=intake, freeze=freeze, fresh=fresh, portfolio=portfolio, grade=grade)
    for step in action.split(","):
        actions[step](*args)


if __name__ == "__main__":
    main()
