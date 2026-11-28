"""Run and checkpoint the bounded widened Separator practice experiment."""
from datetime import datetime
from importlib.metadata import version
from math import comb, factorial, log2
from random import SystemRandom
import signal
import shutil
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jc1962_cases import absent_letters, replay, replay_class
from jl1966_cases import at_zero, score
import jl1966_run as old
from nj1775_model import bank_count, separated
from ra1941_model import A, N, prices, subfactorial

OUT = ROOT / "results/widesep_1993_20261128"
WORK = OUT / "generated"
LAUNCHER = WORK / "ws1993_limit"
CAP = 900
HARD_SECONDS = 10800
BIT_LIMIT = 767
K = 36
EDITIONS = ("EN1", "EN2", "FI1", "FI2")
DEV = {
    "EN1-m11": dict(edition="EN1", seed="1993-dev-EN1-m11", m=11, controls=True,
                    wrong_crib_donor="EN2-m21"),
    "EN2-m21": dict(edition="EN2", seed="1993-dev-EN2-m21", m=21, controls=True,
                    wrong_crib_donor="EN1-m11"),
    "FI1-m21": dict(edition="FI1", seed="1993-dev-FI1-m21", m=21, controls=True,
                    wrong_crib_donor="FI2-m11"),
    "FI2-m11": dict(edition="FI2", seed="1993-dev-FI2-m11", m=11, controls=True,
                    wrong_crib_donor="FI1-m21"),
    "EN1-m16": dict(edition="EN1", seed="1993-dev-EN1-m16", m=16, fixed_comparison=True),
}


def checkpoint(name, status, **data):
    start = read(OUT / "START.json")
    row = dict(status=status, utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               free_bytes=shutil.disk_usage(ROOT).free, **data)
    write(OUT / f"{name}.json", row)
    print(name, status, row["awake_seconds"], flush=True)
    return row


def stage(name):
    start = read(OUT / "START.json")
    deadline = start["start_awake"] + HARD_SECONDS - 180
    if awake() >= deadline:
        raise TimeoutError(f"Awake deadline reached before {name}")
    checkpoint(f"{name}_START", "RUNNING", deadline_awake=deadline)
    free_disk()
    return deadline


def launch(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("Awake deadline reached before worker launch")
    entry, *worker_args = args
    cmd = [str(LAUNCHER), str(5 << 30), str(cap), sys.executable, "-B",
           str(ROOT / "scripts" / entry), *map(str, worker_args)]
    with log.open("wb") as stream:
        process = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    return dict(process=process, utc=utc(), start=awake(), peak=0, threads=0,
                stdout=log, cpu_outer=cap)


def run_paths(paths, deadline, *, fixed=()):
    entries = {}
    for tag, path in paths.items():
        for name in ("status.json", "witnesses.json", "worker.log"):
            assert not path.with_name(name).exists(), path.with_name(name)
        args = (("ws1993_worker.py", path, "fixed") if tag in fixed else
                ("ws1993_worker.py", path))
        entries[tag] = path, args
    old.guard.launch = launch
    processes = old.guard.run_batch([
        (tag, args, path.with_name("worker.log"), CAP) for tag, (path, args) in entries.items()
    ], deadline)
    return {tag: (old.receipt(path, processes[tag], CAP) if tag in fixed
                  else wide_receipt(path, processes[tag])) for tag, path in paths.items()}


def move_size(witness):
    return sum(d != s for d, s in enumerate(witness["separator_row"]))


def wide_receipt(path, process):
    case = at_zero(read(path))
    status = process.get("watchdog")
    progress = read(path.with_name("status.json")) or {}
    witness_path = path.with_name("witnesses.json")
    witnesses = read(witness_path) or []
    assert len(witnesses) <= 1
    sizes = [move_size(key) for key in witnesses]
    for key, size in zip(witnesses, sizes, strict=True):
        assert case["width"][0] <= size <= case["width"][1]
        replay(dict(case, width=size), key)
    if status is None:
        code = process["returncode"]
        if code in (-signal.SIGPROF, -signal.SIGXCPU) or (
                code == -signal.SIGKILL and process["process_cpu_seconds"] >= CAP):
            status = "CAPPED"
        elif code == 0 and progress.get("status") == ("KEY" if witnesses else "KEYLESS"):
            status = progress["status"]
        else:
            status = "ERROR"
    return dict(status=status, process=process, progress=progress, budget_cpu_seconds=CAP,
                input=pin(path), witness_count=len(witnesses),
                witnesses=pin(witness_path) if witnesses else None,
                reencrypted_messages=len(case["ciphertext"]) if witnesses else 0,
                recovered_m=sizes[0] if sizes else None)


def budget():
    reset_count = factorial(N)
    bank_mod_rotation = bank_count(N, A) * factorial(A) // N
    assert bank_count(N, A) * factorial(A) == bank_mod_rotation * N
    baseline = reset_count * bank_mod_rotation
    moves = [comb(N, m) * subfactorial(m) for m in range(N + 1)]
    sizes = [m for m in range(2, N + 1) if baseline * moves[m] <= 1 << BIT_LIMIT]
    assert sizes == list(range(sizes[0], sizes[-1] + 1))
    assert round(log2(baseline * moves[16]), 10) == round(prices("Separator16")["total_bits"], 10)
    union = log2(baseline * sum(moves[m] for m in sizes))
    assert union <= BIT_LIMIT
    return dict(limit_bits=BIT_LIMIT, reset_bits=log2(reset_count),
                reader_prior_bits_mod_rotation=log2(bank_mod_rotation),
                unrestricted_reader_union_bits=log2(reset_count * factorial(N - 1)
                    // factorial(N - A) * sum(moves[m] for m in sizes)),
                allowed_sizes=sizes, nonidentity_union_bits=union,
                fixed_sizes=[dict(m=m, move_bits=log2(count) if count else None,
                                  key_bits=log2(baseline * count) if count else None,
                                  inside_M=m in sizes)
                             for m, count in enumerate(moves)])


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = stage("STAGE1")
    from ws1993_toys import audit

    toys = OUT / "TOYS.json"
    if not toys.exists():
        audit(toys)
    assert read(toys)["status"] == "PASS"
    cost = budget()
    write(OUT / "BUDGET.json", cost)
    low, high = cost["allowed_sizes"][0], cost["allowed_sizes"][-1]
    paths = {}
    for tag in ("EN1", "FI1"):
        for kind, bounds in (("singleton", [16, 16]), ("wide", [low, high])):
            label = f"{tag}-{kind}"
            path = old.frozen_packet(WORK / "agreement" / label, 36, tag)
            write(path, dict(read(path), width=bounds))
            paths[label] = path
    cases = run_paths(paths, end)
    archive = read(old.OUT / "K36_v2.json")["cases"]
    for label, row in cases.items():
        tag, kind = label.split("-")
        score(row, tag)
        spec = archive[tag]["witnesses"]
        verify(spec)
        expected = read(ROOT / spec["path"])[0]
        found = read(ROOT / row["witnesses"]["path"])[0] if row["witnesses"] else None
        absent = absent_letters(at_zero(read(paths[label])))
        row["same_replay_class"] = found is not None and replay_class(
            found["plaintext"], absent) == replay_class(expected["plaintext"], absent)
        row["same_canonical_witness"] = found == expected
        if kind == "singleton":
            assert row["same_replay_class"] and row["status"] == "KEY"
        if found:
            assert row["same_replay_class"] and row["reencrypted_messages"] == 9
        assert row["status"] in ("KEY", "CAPPED")
    checkpoint("STAGE1", "PASS", cases=cases, toy_oracle=pin(toys), budget=pin(OUT / "BUDGET.json"))


def archive_membership():
    end = stage("ARCHIVE_MEMBERSHIP")
    costs = read(OUT / "BUDGET.json")
    sizes = costs["allowed_sizes"]
    trials = {}
    for tag, row in read(old.OUT / "K36_v2.json")["cases"].items():
        prior = ROOT / verify(row["witnesses"])["path"]
        path = old.frozen_packet(WORK / "archive-membership" / tag, 36, tag)
        write(path, dict(read(path), width=[sizes[0], sizes[-1]]))
        trials[tag] = path, prior, path.with_name("membership.json")
    old.guard.launch = launch
    contexts = {}
    # Sequential runs leave the second worker slot to the open archived search.
    for tag, (path, witness, result) in trials.items():
        raw = old.guard.run_batch([(tag, ("ws1993_worker.py", path, "archive-membership",
                                         witness, result), path.with_name("worker.log"), CAP)], end)
        assert raw[tag]["returncode"] == 0 and read(result)["status"] == "PASS"
        contexts[tag] = dict(process=raw[tag], input=pin(path), fitted_witness=pin(witness),
                             result=read(result))
    checkpoint("ARCHIVE_MEMBERSHIP", "PASS", cases=contexts)


def freeze():
    stage("FREEZE")
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert read(OUT / "ARCHIVE_MEMBERSHIP.json")["status"] == "PASS"
    archive = read(old.FREEZE)
    sources = [pin(ROOT / "scripts" / f"ws1993_{part}.py")
               for part in ("cases", "model", "run", "toys", "worker")]
    sizes = read(OUT / "BUDGET.json")["allowed_sizes"]
    plan = dict(solver="ws1993-v1", base_solver="jc1966-v2",
                support_bounds=[sizes[0], sizes[-1]], support_sizes=sizes,
                k=K, budget_cpu_seconds_per_case=CAP, max_workers=2, max_private_gib_per_worker=5,
                hard_awake_seconds=HARD_SECONDS, source=sources + archive["source"],
                launcher=pin(LAUNCHER), guard_library=pin(WORK / "mf1956_vm.dylib"),
                compiler=old.compiler_version(), python=sys.version,
                python_sat=version("python-sat"), scipy=version("scipy"),
                backend=archive["backend"], archive=pin(old.FREEZE), budget=pin(OUT / "BUDGET.json"),
                frame=archive["frame"], source_plan=archive["source_plan"], books=archive["fresh_books"],
                dev=DEV, fresh_editions=EDITIONS, practice_validation=pin(OUT / "STAGE1.json"),
                archive_membership=pin(OUT / "ARCHIVE_MEMBERSHIP.json"),
                crib=archive["crib"], gauge=archive["gauge"],
                model="Reuse jc1966-v2. Replace the exact space-move support requirement with "
                      "two bounds in crib propagation and SAT; keep the inherited search intact.",
                reader_prior="The count uses the separated-reader sampling prior from step 1941. "
                             "The inherited join searches all injective reader banks.",
                scoring="Seal first witness hashes and outcomes before answer grading. "
                        "Require nine exact physical re-encryptions and at least 98% characters "
                        "correct under one crib-anchored renaming, as in steps 1878 and 1966. "
                        "A differing legal key or an equivalent differing plaintext may count. "
                        "Record exact replay-class equality, m equality and separated sites separately.",
                controls="For each off-16 dev deck, W4 with same reset, sites and text; a glyph "
                         "shuffle preserving the opening tree, 120 distinct cells, per-message glyph "
                         "counts and adjacent repeats; a same-language donor crib preserving spaces. "
                         "For each fresh deck, identical W4 and shuffle procedures. "
                         "900 CPU seconds per control; any verified control key fails. "
                         "A keyless cap is recorded as unresolved, and worker errors fail the gate.",
                development_gate="At least two of four off-16 dev reads and zero control keys.",
                fresh_gate="At least three of four synthetic reads with zero control keys. "
                           "Record m equality per read; only a passing gate allows 30-cell feasibility.",
                fresh_draw="Push the pilot decision and four independent 128-bit seeds before "
                           "generation. Draw m uniformly from the range with a dedicated subseed. "
                           "Two EN and two FI editions. No redraws; report adjacent repeats.",
                feasibility=dict(k=30, dev_tag="FI2-m11"),
                scope="Opened synthetic practice only. No Eye input or owner-gate run is authorized.")
    for spec in [*plan["source"], plan["frame"], plan["source_plan"], *plan["books"].values()]:
        verify(spec)
    write(OUT / "FREEZE.json", plan)
    checkpoint("FREEZE_READY", "READY_TO_PUSH", protocol=pin(OUT / "FREEZE.json"))


def require_pushed(path):
    relative = str(path.relative_to(ROOT))
    assert old.git("show", f"origin/main:{relative}") == path.read_bytes(), relative
    return old.git("log", "-1", "--format=%H", "origin/main", "--", relative).decode().strip()


def protocol():
    path = OUT / "FREEZE.json"
    revision = require_pushed(path)
    plan = read(path)
    for spec in [*plan["source"], plan["launcher"], plan["guard_library"], plan["frame"],
                 plan["source_plan"], *plan["books"].values(), plan["budget"], plan["archive"]]:
        verify(spec)
    assert (sys.version, version("python-sat"), version("scipy"), old.compiler_version()) == (
        plan["python"], plan["python_sat"], plan["scipy"], plan["compiler"])
    return plan, revision


def panel(label, plan, draws, deadline, *, k=K, use_controls=True):
    from ws1993_cases import generate

    paths, evaluator, planted = generate(plan, draws, WORK / label.lower(), k, use_controls=use_controls)
    checkpoint(f"{label}_PACKETS", "GENERATED", k=k, files={tag: pin(path) for tag, path in paths.items()},
               answer_pins={tag: row["answer"] for tag, row in planted.items()})
    fixed = {f"{tag}-fixed" for tag, draw in draws.items() if draw.get("fixed_comparison")}
    cases = run_paths(paths, deadline, fixed=fixed)
    checkpoint(f"{label}_SEALED", "SEALED_BEFORE_SCORING", k=k,
               cases={tag: {field: row[field] for field in
                            ("input", "status", "witnesses", "reencrypted_messages")}
                      for tag, row in cases.items()})
    for tag, row in cases.items():
        base = tag.removesuffix("-fixed")
        if base not in draws:
            continue
        score(row, base, evaluator, threshold=98)
        row["planted_m"] = planted[base]["m"]
        row["m_matches"] = None
        row["same_replay_class"] = None
        if row["witness_count"]:
            found = read(ROOT / row["witnesses"]["path"])[0]
            row["recovered_m"] = move_size(found)
            row["m_matches"] = row["recovered_m"] == row["planted_m"]
            row["spaced_reader_bank"] = separated(found["sites"], N)
            row["same_replay_class"] = row["correct_characters"] == row["total_characters"]
            assert row["reencrypted_messages"] == 9 and row["status"] == "KEY"
    controls = {tag: row for tag, row in cases.items() if tag not in draws and tag not in fixed}
    return cases, controls, planted


def clean_controls(controls):
    return all(not row["witness_count"] and row["status"] in ("KEYLESS", "CAPPED")
               for row in controls.values())


def pilot():
    end = stage("STAGE2")
    plan, revision = protocol()
    cases, controls, planted = panel("DEV", plan, plan["dev"], end)
    off = {tag: cases[tag] for tag, draw in plan["dev"].items() if draw["m"] != 16}
    assert len(off) == 4 and len(controls) == 3 * len(off)
    count = sum(row["read"] for row in off.values())
    wide = cases["EN1-m16"]["process"].get("process_cpu_seconds")
    fixed = cases["EN1-m16-fixed"]["process"].get("process_cpu_seconds")
    complete = all(row["status"] in ("KEY", "KEYLESS", "CAPPED") for row in cases.values())
    passed = count >= 2 and clean_controls(controls) and complete
    checkpoint("STAGE2", "PASS" if passed else ("GATE_FAIL" if complete else "INCOMPLETE"),
               freeze_commit=revision, off16_reads=count, off16_total=len(off), cases=cases,
               planted=planted, control_keys=sum(r["witness_count"] for r in controls.values()),
               control_keyless=sum(r["status"] == "KEYLESS" for r in controls.values()),
               paired_process_cpu_seconds=dict(unknown=wide, fixed=fixed,
                   ratio=wide/fixed if wide and fixed else None))
    if not passed:
        checkpoint("STAGE3", "GATED_BY_PILOT", attempted=0)
        checkpoint("STAGE4", "GATED_BY_PILOT", attempted=0)


def draw():
    stage("FRESH_DRAW")
    plan, revision = protocol()
    pilot_path = OUT / "STAGE2.json"
    assert read(pilot_path)["status"] == "PASS"
    path = OUT / "FRESH_SEEDS.json"
    assert not path.exists(), "The four fresh seeds are already drawn"
    rng = SystemRandom()
    draws = {f"fresh-{edition}": dict(edition=edition, seed=f"{rng.getrandbits(128):032x}", controls=True)
             for edition in plan["fresh_editions"]}
    write(path, dict(freeze_commit=revision, pilot=pin(pilot_path), draws=draws, utc=utc()))
    checkpoint("FRESH_DRAW", "DRAWN_READY_TO_PUSH", seeds=pin(path))


def fresh():
    end = stage("STAGE3")
    plan, revision = protocol()
    path = OUT / "FRESH_SEEDS.json"
    seeds_commit = require_pushed(path)
    require_pushed(OUT / "STAGE2.json")
    seeds = read(path)
    verify(seeds["pilot"])
    assert seeds["freeze_commit"] == revision and read(OUT / "STAGE2.json")["status"] == "PASS"
    draws = seeds["draws"]
    cases, controls, planted = panel("FRESH", plan, draws, end)
    assert len(draws) == 4 and len(controls) == 2 * len(draws)
    count = sum(cases[tag]["read"] for tag in draws)
    complete = all(row["status"] in ("KEY", "KEYLESS", "CAPPED") for row in cases.values())
    passed = count >= 3 and clean_controls(controls) and complete
    checkpoint("STAGE3", "PASS" if passed else ("GATE_FAIL" if complete else "INCOMPLETE"),
               seed_commit=seeds_commit, reads=count, attempted=len(draws), cases=cases, planted=planted,
               control_keys=sum(r["witness_count"] for r in controls.values()),
               control_keyless=sum(r["status"] == "KEYLESS" for r in controls.values()))
    if not passed:
        checkpoint("STAGE4", "GATED_BY_FRESH", attempted=0)


def feasibility():
    end = stage("STAGE4")
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    plan, _ = protocol()
    config = plan["feasibility"]
    tag, k = config["dev_tag"], config["k"]
    cases, _, planted = panel("FEASIBILITY", plan, {tag: plan["dev"][tag]}, end, k=k, use_controls=False)
    checkpoint("STAGE4", "FEASIBILITY_ONLY", k=k, attempted=1, cases=cases, planted=planted)


def intake(start_utc):
    if not (OUT / "START.json").exists():
        start_wall = datetime.fromisoformat(start_utc).timestamp()
        write(OUT / "START.json", dict(start_utc=start_utc, hard_awake_seconds=HARD_SECONDS,
                                       start_awake=awake() - (time.time() - start_wall),
                                       meter="macOS CLOCK_UPTIME_RAW, anchored to the UTC intake start",
                                       free_bytes=shutil.disk_usage(ROOT).free,
                                       revision=old.git("rev-parse", "HEAD").decode().strip()))
    end = stage("STAGE0")
    archived = read(old.FREEZE)
    for spec in [*archived["source"], archived["practice_packets"]]:
        verify(spec)
    assert (sys.version, version("python-sat"), version("scipy"), old.compiler_version()) == (
        archived["python"], archived["python_sat"], archived["scipy"], archived["compiler"])
    subprocess.run(["clang", "-O2", "scripts/jl1966_limit.c", "-o", str(LAUNCHER)], check=True)
    subprocess.run(["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY", "scripts/sh1723_limit.c",
                    "-o", str(WORK / "mf1956_vm.dylib")], check=True)
    paths = {
        kind: old.frozen_packet(WORK / "intake" / kind, 36, "FI1", kind)
        for kind in ("plant", "W4")
    }
    cases = run_paths(paths, end, fixed=paths)
    plant, control = cases["plant"], cases["W4"]
    previous = read(old.OUT / "K36_v2.json")["cases"]["FI1"]
    verify(previous["witnesses"])
    found = read(ROOT / plant["witnesses"]["path"])[0] if plant["witnesses"] else None
    expected = read(ROOT / previous["witnesses"]["path"])[0]
    absent = absent_letters(at_zero(read(paths["plant"])))
    same_class = found is not None and replay_class(found["plaintext"], absent) == replay_class(
        expected["plaintext"], absent)
    same_canonical_key = found == expected
    score(plant, "FI1")
    passed = (same_class and plant["status"] == "KEY" and plant["read"]
              and plant["reencrypted_messages"] == 9 and control["status"] == "KEYLESS"
              and not control["witness_count"])
    checkpoint("STAGE0", "PASS" if passed else "FAIL", archive=pin(old.OUT / "K36_v2.json"),
               same_replay_class=same_class, same_canonical_witness=same_canonical_key,
               cases=cases, launcher=pin(LAUNCHER), guard_library=pin(WORK / "mf1956_vm.dylib"))


def main():
    environment(WORK)
    interruptible()
    action, *args = sys.argv[1:]
    try:
        globals()[action](*args)
    except (OSError, TimeoutError, AssertionError, ValueError, subprocess.SubprocessError) as err:
        checkpoint(action.upper(), "STOPPED", reason=repr(err))
        raise


if __name__ == "__main__":
    main()
