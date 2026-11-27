"""Own the awake meter, practice packets, frozen ladder, and worker receipts."""
from importlib.metadata import version
from random import SystemRandom
import shutil
import signal
import subprocess
import sys

from cm1959_run import CONTROLS, FRESH, PILOT, committed
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jc1962_cases import absent_letters, packet, replay, replay_class
from jl1966_cases import at_zero, make_pattern, score
from jl1966_worker import WORK
import mf1956_run as guard

OUT = WORK.parent
OLD = ROOT / "results/joincrib_1962_20261127"
ARCHIVE = "d8418e703"
CAP = 900
LADDER = (36, 24, 18, 12)
FREEZE = OUT / "FREEZE.json"
SEEDS = OUT / "FRESH_SEEDS.json"
PACKETS = OUT / "PRACTICE_PACKETS.json"
KINDS = ("plant", *CONTROLS)


def git(*arguments):
    return subprocess.check_output(["git", *arguments], cwd=ROOT, timeout=60)


def checkpoint(label, status, **fields):
    start = read(OUT / "START.json")
    row = dict(status=status, utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{label}.json", row)
    print(label, status, row["awake_seconds"], flush=True)
    return row


def stage(label, limit=None):
    start = read(OUT / "START.json")
    deadline = start["start_awake"] + start["hard_awake_seconds"] - 180
    if limit:
        deadline = min(deadline, start["start_awake"] + limit)
    free_disk()
    if awake() >= deadline:
        raise TimeoutError(f"No awake time remains for {label}")
    checkpoint(f"{label}_START", "RUNNING", deadline_awake=deadline)
    return deadline


def launch(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("No awake time remains to launch the solver")
    cmd = [str(guard.LAUNCHER), str(5 << 30), str(cap), sys.executable, "-B",
           str(ROOT / "scripts/jl1966_worker.py"), *map(str, args)]
    with log.open("wb") as stream:
        process = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=process, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def receipt(path, process, cap):
    case = read(path)
    if "pattern" in case:
        case = at_zero(case)
    progress = read(path.with_name("status.json")) or {}
    witness_file = path.with_name("witnesses.json")
    witnesses = read(witness_file) or []
    status = process.get("watchdog")
    if status is None:
        code = process["returncode"]
        if code in (-signal.SIGPROF, -signal.SIGXCPU) or (
                code == -signal.SIGKILL and process["process_cpu_seconds"] >= cap):
            status = "CAPPED"
        elif code != 0 or progress.get("status") not in {"KEY", "KEYLESS", "NO_SECOND", "SECOND_CLASS"}:
            status = "ERROR"
        else:
            status = progress["status"]
    blocked = read(path.with_name("blocked_replay.json"))
    for witness in witnesses:
        replay(case, witness)
        if blocked is not None:
            absent = absent_letters(case)
            assert replay_class(witness["plaintext"], absent) != replay_class(blocked, absent)
    return dict(status=status, process=process, progress=progress, budget_cpu_seconds=cap,
                input=pin(path), witness_count=len(witnesses), witnesses=pin(witness_file) if witnesses else None,
                reencrypted_messages=len(case["ciphertext"]) if witnesses else 0)


def batch(jobs, deadline, extras=(), cap=CAP):
    specs = [(tag, args, path.with_name("worker.log"), cap) for tag, (path, args) in jobs.items()]
    raw = guard.run_batch([*specs, *extras], deadline)
    return {tag: receipt(path, raw[tag], cap) for tag, (path, _) in jobs.items()}, raw


def jobs(files, *, machine="v2", mode="first"):
    return {tag: (path, ("solve", path, mode, machine)) for tag, path in files.items()}


def intake():
    end = stage("STAGE0", 1200)
    guard.compile_guard()
    named_sources = tuple(sorted((ROOT / "scripts").glob("jc1962_*.py")))
    old_plan = read(OLD / "FREEZE.json")
    for item in old_plan["source"]:
        p = ROOT / item["path"]
        verify(item)
        assert p.read_bytes() == git("show", f"{ARCHIVE}:{item['path']}")
    source_copy = WORK / "d8418e703"
    source_copy.mkdir(exist_ok=True)
    for path in named_sources:
        (source_copy / path.name).write_bytes(git("show", f"{ARCHIVE}:{path.relative_to(ROOT)}"))

    pins = {}
    for spec, expected in old_plan["practice_inputs"].items():
        k, tag, kind = spec.split("/")
        dst = WORK / "archived-packets" / f"K{k}" / f"{tag}-{kind}"
        exact = packet(dst, tag, kind, int(k))
        pins[spec] = verify(expected, exact)
    named = ROOT / pins["48/EN1/plant"]["path"]
    cases, _ = batch({"EN1": (named, ("archived", named))}, end, cap=600)
    row = cases["EN1"]
    score(row, "EN1", pattern_crib=False, anchor=read(named)["space_site"])
    assert row["status"] == "KEY" and row["correct_characters"] == 1027 and row["reencrypted_messages"] == 9
    checkpoint("ARCHIVED_REPLAY", "PASS", row=row, revision=ARCHIVE, verified_packets=pins)

    path = make_pattern(WORK / "stage0-pattern/input.json", read(named))
    toys = OUT / "SYMMETRY_TOYS.json"
    cases, raw = batch(jobs({"EN1": path}, machine="v1"), end,
                       extras=[("symmetry", ("toys", toys, "symmetry"), WORK / "symmetry.log", 600)],
                       cap=600)
    patterned = cases["EN1"]
    score(patterned, "EN1")
    assert patterned["status"] == "KEY" and patterned["correct_characters"] == 1027
    assert raw["symmetry"]["returncode"] == 0 and read(toys)["status"] == "PASS"
    checkpoint("STAGE0", "PASS", archive=pin(OUT / "ARCHIVED_REPLAY.json"),
               symmetry="YES", symmetry_toys=pin(toys), pattern_replay=patterned)


def native_build():
    subprocess.run(["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(guard.LAUNCHER)],
                   cwd=ROOT, check=True, timeout=60)


def pattern_packet(path, tag, kind, k):
    named = packet(WORK / "pattern-source" / f"K{k}" / f"{tag}-{kind}", tag, kind, k)
    return make_pattern(path, read(named))


def validate_build():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = stage("VALIDATION")
    native_build()
    cases_dir = WORK / "validation"
    files = {
        "full-EN1": pattern_packet(cases_dir / "full-EN1/input.json", "EN1", "plant", None),
        **{f"48-{tag}": pattern_packet(cases_dir / f"48-{tag}/input.json", tag, "plant", 48)
           for tag in PILOT},
    }
    toys = OUT / "TOYS.json"
    extra = ("toys", ("toys", toys, "join"), WORK / "toys.log", CAP)
    cases, raw = batch(jobs(files), end, extras=[extra])
    for name, row in cases.items():
        score(row, name.split("-")[-1])
    ok = (all(row["status"] == "KEY" and row["read"] for row in cases.values())
          and cases["full-EN1"]["exact_key"] and raw["toys"]["returncode"] == 0
          and read(toys)["status"] == "PASS")
    checkpoint("VALIDATION", "PASS" if ok else "FAIL", cases=cases,
               toys=pin(toys) if toys.exists() else None, toy_process=raw["toys"])
    assert ok


def compact_packets():
    """Store each ciphertext once, with a separate table of pattern cribs."""
    bodies, patterns, inputs = {}, {}, {}
    for k in (48, *LADDER):
        for tag in PILOT:
            for kind in KINDS:
                path = pattern_packet(WORK / "frozen-packets" / str(k) / f"{tag}-{kind}/input.json",
                                      tag, kind, k)
                packet_id = f"{k}/{tag}/{kind}"
                body_kind = "plant" if kind == "wrong-crib" else kind
                body_id = f"{tag}/{body_kind}"
                packet_case = read(path)
                crib = packet_case.pop("pattern")
                assert bodies.setdefault(body_id, packet_case) == packet_case
                pattern_kind = "wrong-crib" if kind == "wrong-crib" else "plant"
                crib_id = f"{k}/{tag}/{pattern_kind}"
                assert patterns.setdefault(crib_id, crib) == crib
                inputs[packet_id] = dict(spec=pin(path), body=body_id, crib=crib_id)
            good = patterns[f"{k}/{tag}/plant"]
            wrong = patterns[f"{k}/{tag}/wrong-crib"]
            space = bodies[f"{tag}/plant"]["reader_count"] - 1
            assert good != wrong
            assert [[a == space for a in line] for line in good] == [
                [a == space for a in line] for line in wrong]
    write(PACKETS, dict(bodies=bodies, patterns=patterns, inputs=inputs))


def source_pins(old):
    paths = {item["path"] for item in old["source"]}
    paths.update(str(path.relative_to(ROOT)) for path in (ROOT / "scripts").glob("jl1966_*"))
    return [pin(ROOT / name) for name in sorted(paths)]


def freeze():
    stage("FREEZE")
    assert read(OUT / "VALIDATION.json")["status"] == "PASS"
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    old = read(OLD / "FREEZE.json")
    for item in [old["frame"], old["source_plan"], *old["fresh_books"].values()]:
        verify(item)
    compact_packets()
    plan = dict(
        version="jc1966-v2", v1_revision=ARCHIVE, puzzle_law="Separator16",
        source=source_pins(old), launcher=pin(guard.LAUNCHER),
        compiler=compiler_version(), python=sys.version, scipy=version("scipy"),
        python_sat=version("python-sat"), backend="CaDiCaL 1.9.5",
        crib="First k post-frame characters of each message, including spaces. Ordinary pattern "
             "tokens are numbered across the nine prefixes by first occurrence. Space has one "
             "separate token. No letter identities or key components are supplied.",
        gauge="Fix the space site to zero by rotating the reset deck and conjugating the move. "
              "Order the sites of unused pattern tokens within this fixed gauge.",
        changes=[
            "Extend the same SAT instance through k, k+12, k+32 and full depth. Warm horizons "
            "receive up to 40 process CPU seconds each in conflict-limited chunks. A warm UNSAT "
            "is decisive. A cap adds the next horizon with the same clauses and learned state.",
            "Make crib-implied reader offset links reciprocal.",
            "Add two-way observed-card transport across known space moves and small-domain "
            "different-glyph prohibitions in the shared move matrix.",
        ],
        second="At the selected rung block the first plaintext replay class, preserving crib "
               "tokens and treating all unnamed ordinary tokens up to shared renaming. Report "
               "exactly one if exhausted, at least two upon another witness, or open if capped. "
               "Build the full horizon immediately for this search.",
        pilot="Compare v2 and v1 on EN1 and FI1 at k=36 using identical space-zero pattern packets. "
              "Use v2 if it reads either deck. If only v1 reads, label a regression and use v1. "
              "If neither reads, stop after the pilot.",
        selection="A pilot read is 100% correct after one shared renaming and must re-encrypt "
                  "all nine messages. Descend 24,18,12 until both decks fail a rung. Run the "
                  "controls, class search and fresh panel at the lowest timed rung with two reads.",
        ladder=list(LADDER), controls=old["controls"].replace("wrong crib", "wrong pattern"),
        practice_packets=pin(PACKETS), donors=old["donors"], frame=old["frame"],
        source_plan=old["source_plan"], fresh_books=old["fresh_books"],
        fresh_labels=list(FRESH),
        seed_draw="Draw four independent 128-bit seeds once after the freeze is pushed. Push "
                  "the draw before any fresh plant is generated. Use the inherited source and "
                  "key generator and independent public editions.",
        fresh_grade="Seal all dispositions and first-witness hashes before grading. Require "
                    "98% character accuracy after a single global renaming anchored by the crib, "
                    "with exact re-encryption of all nine messages under the renamed legal key.",
        worker_cpu_seconds=CAP, memory_private_bytes=5 << 30, awake_limit_seconds=12600,
        max_workers=2, scope="Tier 1 synthetic practice only. No Eye input or recovery gate.",
    )
    write(FREEZE, plan)
    checkpoint("FREEZE_READY", "FROZEN", protocol=pin(FREEZE))


def compiler_version():
    return subprocess.check_output(["clang", "--version"], cwd=ROOT, text=True, timeout=30).strip()


def draw():
    stage("SEEDS")
    revision = committed(FREEZE)
    assert not SEEDS.exists()
    rng = SystemRandom()
    write(SEEDS, dict(status="DRAWN_AFTER_PUSH", freeze_commit=revision, utc=utc(),
                      seeds={tag: f"{rng.getrandbits(128):032x}" for tag in FRESH}))
    checkpoint("SEEDS", "DRAWN", seeds=pin(SEEDS))


def audit_freeze():
    freeze_commit = committed(FREEZE)
    seeds_commit = committed(SEEDS)
    plan, seed_draw = read(FREEZE), read(SEEDS)
    assert seed_draw["freeze_commit"] == freeze_commit
    for item in [*plan["source"], plan["frame"], plan["source_plan"], plan["launcher"],
                 plan["practice_packets"], *plan["fresh_books"].values()]:
        verify(item)
    assert (sys.version, version("python-sat"), version("scipy"), compiler_version()) == (
        plan["python"], plan["python_sat"], plan["scipy"], plan["compiler"])
    checkpoint("STAGE1", "PASS", freeze_commit=freeze_commit, seeds_commit=seeds_commit,
               validation=pin(OUT / "VALIDATION.json"))
    return plan, seed_draw


def frozen_packet(folder, k, tag, kind="plant"):
    data = read(PACKETS)
    item = data["inputs"][f"{k}/{tag}/{kind}"]
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "input.json"
    write(path, data["bodies"][item["body"]] | {"pattern": data["patterns"][item["crib"]]})
    verify(item["spec"], path)
    return path


def run_rung(k, machine, end):
    files = {tag: frozen_packet(WORK / machine / f"K{k}" / tag, k, tag) for tag in PILOT}
    cases, _ = batch(jobs(files, machine=machine), end)
    for tag, row in cases.items():
        score(row, tag)
    reads = sum(row["read"] for row in cases.values())
    checkpoint(f"K{k}_{machine}", "READ" if reads else "NO_EXACT_READ", k=k,
               solver=machine, reads=reads, cases=cases)
    return reads


def selected_controls(k, machine):
    end = stage("CONTROLS")
    files = {f"{tag}-{kind}": frozen_packet(WORK / "controls" / f"{tag}-{kind}", k, tag, kind)
             for tag in PILOT for kind in CONTROLS}
    cases, _ = batch(jobs(files, machine=machine), end)
    quiet = all(row["status"] in {"KEYLESS", "CAPPED"} and not row["witness_count"]
                for row in cases.values())
    checkpoint("CONTROLS", "QUIET" if quiet else "CONTROL_FAILURE", k=k,
               solver=machine, cases=cases)
    return quiet


def second_classes(k, machine):
    end = stage("REPLAY_CLASSES")
    first = read(OUT / f"K{k}_{machine}.json")["cases"]
    files = {}
    for tag, row in first.items():
        files[tag] = frozen_packet(WORK / "second" / tag, k, tag)
        witness = read(ROOT / row["witnesses"]["path"])[0]
        write(files[tag].with_name("blocked_replay.json"), witness["plaintext"])
    cases, _ = batch(jobs(files, machine=machine, mode="second"), end)
    for row in cases.values():
        row.update(classes_lower_bound=1 + bool(row["witness_count"]),
                   count_exact=row["status"] == "NO_SECOND")
    checkpoint("REPLAY_CLASSES", "COMPLETE", k=k, solver=machine, cases=cases)


def fresh(k, machine, plan, seed_draw):
    from jc1962_fresh import generate

    end = stage("STAGE4")
    raw, evaluator, draws = generate(plan, seed_draw["seeds"], WORK / "fresh-evaluator", k)
    files = {tag: make_pattern(WORK / "fresh-solver" / tag / "input.json", read(path))
             for tag, path in raw.items()}
    panels = OUT / "FRESH_PACKETS.json"
    write(panels, {tag: read(path) for tag, path in files.items()})
    checkpoint("FRESH_DRAWS", "GENERATED", k=k, packet_bundle=pin(panels), cases={
        tag: {**draws[tag], "input": pin(path)} for tag, path in files.items()})
    cases, _ = batch(jobs(files, machine=machine), end)
    checkpoint("FRESH_SEALED", "SEALED_BEFORE_ANSWER_SCORING", k=k, cases={
        tag: {field: row[field] for field in ("input", "status", "witnesses", "reencrypted_messages")}
        for tag, row in cases.items()})
    for tag, row in cases.items():
        score(row, tag, evaluator, threshold=98)
    checkpoint("STAGE4", "COMPLETE", k=k, solver=machine,
               reads=sum(row["read"] for row in cases.values()), attempted=4, cases=cases)


def experiment():
    plan, seeds = audit_freeze()
    end = stage("STAGE2")
    k = LADDER[0]
    v2_reads = run_rung(k, "v2", end)
    v1_reads = run_rung(k, "v1", end)
    machine = "v2" if v2_reads else ("v1" if v1_reads else None)
    status = {"v2": "PASS", "v1": "REGRESSION_V1_FALLBACK", None: "PILOT_STOP"}[machine]
    checkpoint("STAGE2", status, k=k, reads={"v2": v2_reads, "v1": v1_reads}, selected=machine)
    if not machine:
        checkpoint("STAGE3", "GATED_PILOT", selected_k=None)
        checkpoint("STAGE4", "GATED_PILOT", reads=None, attempted=0)
        return
    stage("STAGE3")
    counts = {k: v2_reads if machine == "v2" else v1_reads}
    for k in LADDER[1:]:
        end = stage(f"K{k}_{machine}")
        counts[k] = run_rung(k, machine, end)
        if not counts[k]:
            break
    chosen = min((k for k, reads in counts.items() if reads == len(PILOT)), default=None)
    checkpoint("LADDER_DECISION", "SELECTED" if chosen else "NO_DUAL_READ",
               k=chosen, reads=counts, solver=machine)
    if chosen is None:
        checkpoint("STAGE3", "NO_DUAL_READ", reads=counts, selected_k=None)
        checkpoint("STAGE4", "GATED_NO_DUAL_READ", reads=None, attempted=0)
        return
    quiet = selected_controls(chosen, machine)
    second_classes(chosen, machine)
    checkpoint("STAGE3", "COMPLETE", reads=counts, selected_k=chosen,
               solver=machine, controls_quiet=quiet)
    fresh(chosen, machine, plan, seeds)


def main():
    environment(WORK)
    interruptible()
    guard.WORK = WORK
    guard.LAUNCHER = WORK / "jl1966_limit"
    guard.launch = launch
    action = sys.argv[1]
    try:
        globals()[action]()
    except (OSError, TimeoutError, AssertionError, ValueError) as error:
        checkpoint("STOP", "STOPPED", action=action, reason=repr(error))
        raise


if __name__ == "__main__":
    main()
