"""Run the frozen Noita practice union and pin repair at 391 known letters."""
from fractions import Fraction
from pathlib import Path
import argparse
import secrets
import shutil

from fg1389_run import match_null
from ds1484_packets import replay

import kn25_1493_fresh as generator
import kn25_1493_inputs as inputs
import kn25_1493_run as run
import kn25_1493_watch as watch
import kn25_1498_fresh as previous
from lb1394_common import LENGTHS, READERS, awake
from sc1409_replay_io import pin, read, verify, write

WORK = Path("generated/k391_1525")
OUT = Path("results/known391_1525_20261120")
BASE = previous.HISTORY
OPENED = previous.OUT
SOLVER = (WORK / "fresh_solver").resolve()
HISTORICAL_PACKETS = previous.PACKETS
HISTORICAL_PLAN = previous.PLAN
FRACTION_718 = Fraction(7, 18)
EXPECTED_PREFIXES = (37, 39, 45, 38, 52, 47, 45, 45, 43)
BASE_PREFIXES = inputs.PREFIXES
CAP = 1200
PILOT = ("fresh_fi0", "fresh_en1")
DEV = ("fresh_en0", "fresh_fi1", generator.NULL)
WRAPPER = Path(__file__).relative_to(Path.cwd())
CHECKS = WRAPPER.with_name("k391_1525_checks.py")
PINS = WRAPPER.with_name("k391_1525_pins.py")
FREEZE = OUT / "FREEZE.json"
NULL_SEED = WORK / "answers" / "dev_shuffle_seed.json"
PIN_FREEZE = Path("results/pinsolve38_1503_20261120/FREEZE.json")
PIN_CONTROL = Path("results/pinsolve30_25_1514_20261120/STAGE0.json")
FROZEN_DIFF = dict(
    step_1524=["-round(Fraction(13, 34) * n)", "+round(Fraction(7, 18) * n) - 1"],
    step_1520=["-round(Fraction(7, 18) * n)", "+round(Fraction(7, 18) * n) - 1"],
    strict_prefix="Keep the 1524 all-nine strict check against 7/18.",
    panel="Use the 1520 opened plants with shorter cribs and a new shuffle at the new boundary.",
    union="Preserve 1498 arm admission, lazy-then-E+P encounter order and C1.",
    repair="Apply the 1514 whole-pool pinning and truth-removed check on eligible abstentions.",
)


def prefix_sizes(lengths):
    return tuple(round(FRACTION_718 * n) - 1 for n in lengths)


PREFIXES = prefix_sizes(LENGTHS)


def setup():
    previous.WORK, previous.OUT, previous.SOLVER = WORK, OUT, SOLVER
    previous.setup_run()  # The watchdog terminates only the owned child.
    run.STAGE0_DEADLINE = 20 * 60
    generator.reframe = inputs.reframe
    watch.started = lambda: previous.start()["awake_clock"]
    run.started = watch.started
    generator.SOLVER, generator.PREFIXES = SOLVER, PREFIXES
    inputs.PREFIXES = run.PREFIXES = PREFIXES


def verify_frozen():
    commitments = [previous.git_pin(commit, path) for commit, path in (
        ("67c0e5b66", BASE / "FREEZE.json"),
        ("cde0b3b78", HISTORICAL_PLAN),
        ("eb6d35b75", HISTORICAL_PACKETS),
        ("976a2e3ad", OPENED / "FRESH_GRADE.json"),
        ("ddb2f53ce", Path("scripts/kn25_1498_fresh.py")),
    )]
    run.OUT = BASE
    try:
        control = run.verify_freeze()
    finally:
        run.OUT = OUT
    freeze = read(BASE / "FREEZE.json")
    assert tuple(freeze["prefixes"]) == BASE_PREFIXES
    assert freeze["law"] == "L1249" and freeze["cards"] == 29
    assert tuple(freeze["supplied_floor_readers"]) == READERS
    assert freeze["stage_seconds_per_child"]["fresh"] == CAP
    assert freeze["pool_limit_per_engine"] == run.TEXT_CAP == 400
    assert freeze["c1"]["min_correct"] == inputs.MINIMUM == 1007
    assert freeze["memory_watchdog_bytes"] == 4 * watch.GIB
    assert freeze["disk_floor_bytes"] == 6 * watch.GIB and freeze["workers"] == 2
    for item in freeze["copies"]:
        copy = verify(item["copy"])["path"]
        assert run.git("rev-parse", f'{item["revision"]}:{item["path"]}').decode().strip() == item["git_blob"]
        assert run.git("hash-object", copy).decode().strip() == item["git_blob"]
    source = Path(verify(control["root_exporter"]["binary"])["path"])
    binary = WORK / "root_export"
    shutil.copy2(source, binary)
    verify(dict(control["root_exporter"]["binary"], path=str(binary)))
    verify(control["root_exporter"]["source"])
    return control, binary, commitments


def check_shuffle(parent, null):
    assert parent["crib"] == null["crib"]
    for cipher, shuffled, short in zip(parent["ciphertext"], null["ciphertext"], PREFIXES, strict=True):
        assert cipher[:short] == shuffled[:short] and cipher[short:] != shuffled[short:]
        assert sorted(cipher[short:]) == sorted(shuffled[short:])
        assert all(a != b for a, b in zip(shuffled, shuffled[1:]))


def opened_panel():
    run.published(FREEZE)
    sealed = read(HISTORICAL_PACKETS)
    packets = {}
    for tag in generator.PLANTS:
        packet = sealed["cases"][tag]
        assert tuple(row.index(None) for row in packet["crib"]) == BASE_PREFIXES
        packets[tag] = dict(packet, crib=inputs.reframe(packet["crib"]))
    seed = read(NULL_SEED)
    assert generator.digest(seed) == read(FREEZE)["shuffle"]["seed_sha256"]
    parent = packets[generator.PLANTS[0]]
    packets[generator.NULL], attempts = match_null(parent, seed)
    check_shuffle(parent, packets[generator.NULL])
    return packets, attempts


def opened_keys():
    """Recreate the already opened 1498 keys and verify the published commitments."""
    sealed = read(HISTORICAL_PACKETS)
    plan = read(verify(sealed["plan"])["path"])
    seeds = read(OPENED / "FRESH_GRADE.json")["revealed_seeds"]
    path = WORK / "answers" / "opened_seeds.json"
    write(path, seeds)
    path.chmod(0o600)
    fresh_secrets, fresh_reframe = generator.SECRETS, generator.reframe
    generator.SECRETS = path
    generator.reframe = lambda text: [
        row[:n] + [None] * (len(row) - n) for row, n in zip(text, BASE_PREFIXES, strict=True)
    ]
    try:
        packets, keys, _, attempts = generator.generate(plan)
    finally:
        generator.SECRETS, generator.reframe = fresh_secrets, fresh_reframe
        run.environment()
    assert {tag: generator.digest(key) for tag, key in keys.items()} == sealed["answer_sha256"]
    assert packets == sealed["cases"] and attempts == sealed["null_attempts"]
    return keys


def prepare_roots(stage, packets, labels, control, binary, *, precheck=False):
    # Leave the module's freeze location at step 1493, where export_solver
    # verifies the original scripts. Only task-local directories receive files.
    cases, entries = generator.open_cases(dict(cases=packets))
    cases, entries = ({tag: group[tag] for tag in labels} for group in (cases, entries))
    (SOLVER / "assets").mkdir(parents=True, exist_ok=True)
    for asset in control["assets"]:
        source = Path(verify(asset)["path"])
        copy = SOLVER / "assets" / source.name
        if not copy.is_file():
            shutil.copyfile(source, copy)
        verify(dict(asset, path=str(copy)))
    asset_link = WORK / "assets"
    if not asset_link.exists():
        asset_link.symlink_to(SOLVER / "assets", target_is_directory=True)
    assert asset_link.resolve() == SOLVER / "assets"
    timing = run.prepare_roots(cases, entries, binary, stage0=precheck)
    exported = generator.export_solver(entries, control)
    workspace_files = {path for path in SOLVER.rglob("*") if path.is_file()}
    history = {Path(item["path"]) for item in exported}
    assert all(path in history or path.parent == SOLVER / "inputs" for path in workspace_files)
    watch.checkpoint(stage + "_ROOTS", status="PASS", cases=entries, timing=timing,
                     root_exporter=pin(binary), solver_export=exported)
    return entries


def stage(name, **fields):
    watch.checkpoint(name + "_START", status="RUNNING", **fields)
    if previous.remaining() <= watch.RESERVE or shutil.disk_usage(WORK).free < 6 * watch.GIB:
        raise RuntimeError(f"{name}: insufficient awake time or free disk")


def freeze(control, binary, commitments):
    from k391_1525_pins import CAP as PIN_CAP, TEXTS, verify_frozen as verify_pin_stage

    earlier = tuple(round(FRACTION_718 * n) for n in LENGTHS)
    assert PREFIXES == EXPECTED_PREFIXES and sum(PREFIXES) == 391 and sum(LENGTHS) == 1027
    assert all(short == old - 1 and short < old for short, old in zip(PREFIXES, earlier, strict=True))
    pin_deps = verify_pin_stage(control)
    seed = secrets.randbits(128)
    assert not NULL_SEED.exists() and not FREEZE.exists()
    write(NULL_SEED, seed)
    NULL_SEED.chmod(0o600)
    watch.checkpoint(
        "FREEZE", status="FROZEN", synthetic_only=True, law="L1249", cards=29, readers=READERS,
        lengths=LENGTHS, previous_prefixes=earlier, prefixes=PREFIXES, known=sum(PREFIXES), total=sum(LENGTHS),
        strict_prefixes=9, entrypoint_diff=FROZEN_DIFF,
        dependencies=commitments + pin_deps + [pin(path) for path in (WRAPPER, CHECKS, PINS)],
        root_exporter=pin(binary), assets=control["assets"],
        union=dict(arms=run.ENGINES, seconds=CAP, texts=run.TEXT_CAP, admission="1498", selector="C1"),
        shuffle=dict(parent=generator.PLANTS[0], seed_sha256=generator.digest(seed),
                     recipe=pin(Path("scripts/fg1389_run.py")), boundary=PREFIXES),
        repair=dict(condition="C1 abstains and the admitted union has a certificate",
                    pins="Unanimity across all available original certificates outside the crib and last six letters",
                    seconds=PIN_CAP, texts=TEXTS, selector="C1 then 1502 shared-top-20 on original arms only",
                    truth_removed_radius=20, require_zero_wrong_picks=True),
        schedule=dict(pilot=PILOT, development=DEV, workers=2, rss_bytes=4 * watch.GIB,
                      disk_floor_bytes=6 * watch.GIB, minimum_fresh_remaining_seconds=9000,
                      drop_order=["fresh run", "truth-removed views", "shuffle"]),
        rule=dict(known=391, pilot_passes=1, panel_passes=3, denominator=4,
                  minimum_correct=inputs.MINIMUM, exact_reencryption_messages=9,
                  residuals="Each is certified by legal exact ciphertext replay",
                  wrong_picks=0, shuffle_certificates=0),
        children_before_freeze=0,
    )
    run.publish([WRAPPER, CHECKS, PINS, OUT / "START.json", OUT / "STAGE0_START.json", FREEZE],
                "Freeze step 1525 Noita practice settings at 391 letters")
    run.published(FREEZE)


def stage0():
    stage("STAGE0")
    control, binary, commitments = verify_frozen()
    if not FREEZE.exists():
        freeze(control, binary, commitments)
    run.published(FREEZE)
    packets, attempts = opened_panel()
    keys = opened_keys()
    answer_specs = {}
    for tag, key in keys.items():
        assert len(replay(packets[tag], key)) == inputs.TOTAL
        path = WORK / "answers" / f"{tag}.json"
        write(path, key)
        path.chmod(0o600)
        answer_specs[tag] = dict(answer=pin(path))
    watch.checkpoint("OPENED_PACKETS", status="SEALED", cases=packets, shuffle_attempts=attempts,
                     opened_answer_commitments=read(HISTORICAL_PACKETS)["answer_sha256"], freeze=pin(FREEZE))
    entries = prepare_roots("OPENED", packets, generator.PLANTS, control, binary, precheck=True)
    spec = WORK / "checks.json"
    write(spec, dict(cases=entries, answers=answer_specs))

    def check(name, cap, *args):
        return watch.Job(name, cap, lambda _: [watch.PYTHON, "-B", CHECKS, run.output(name), spec, *args],
                         deadline=watch.started() + run.STAGE0_DEADLINE)

    jobs = [check("toys", 120, "toys"), check("wrong_row", 200, "wrong")]
    jobs += [check(f"known_{tag}_{arm}", 210, "plant", tag, arm) for tag in generator.PLANTS for arm in run.ENGINES]
    timing = run.batch(jobs)
    results = {job.name: read(run.output(job.name)) for job in jobs}
    assert all(row["reaped"] and row["watchdog"] is None for row in timing.values())
    assert results["toys"]["status"] == results["wrong_row"]["status"] == "PASS"
    assert all(results[job.name]["status"] == "SAT" and results[job.name]["messages"] == 9 for job in jobs[2:])
    watch.checkpoint("STAGE0", status="PASS", prefixes=PREFIXES, known=sum(PREFIXES),
                     strict_prefixes=9, results=results, timing=timing, opened_keys_replayed=4,
                     freeze=pin(FREEZE), entrypoint_diff=FROZEN_DIFF, shuffle=pin(OUT / "OPENED_PACKETS.json"))
    publish(("OPENED_PACKETS", "OPENED_ROOTS", "STAGE0"), "Verify step 1525 Noita framing and solver controls")


def search(stage, labels, entries, prior=None):
    grades = previous.grade_module()
    raw = dict(prior["cases"]) if prior else {}
    union = dict(prior["union_inputs"]) if prior else {}
    checks = dict(prior["watchdog_checks"]) if prior else {}
    receipts = []
    for tag in labels:
        jobs = [run.run_job(stage.lower(), tag, CAP, entries[tag], arm, SOLVER) for arm in run.ENGINES]
        receipt = OUT / f"{stage}_{tag}_SEAL.json"
        if receipt.is_file():
            sealed = read(receipt)
            raw[tag], union[tag], checks[tag] = (sealed[k] for k in ("engines", "admitted", "watchdog_checks"))
        else:
            assert not any(run.output(job.name).exists() for job in jobs), f"Unsealed output for {tag}"
            timing = run.batch(jobs)
            raw[tag] = {}
            for arm, job in zip(run.ENGINES, jobs, strict=True):
                path = run.output(job.name)
                row = timing[job.name]
                assert row["reaped"] and (row["returncode"] == 0 or row["watchdog"])
                raw[tag][arm] = dict(output=pin(path) if path.is_file() else None, timing=row)
            union[tag], checks[tag] = previous.arm_admission(grades, entries[tag], raw[tag])
            watch.checkpoint(receipt.stem, status="SEALED", engines=raw[tag], admitted=union[tag],
                             watchdog_checks=checks[tag])
        receipts.append(receipt)
    seal = watch.checkpoint(stage + "_SEAL", status="SEALED", cases=raw, union_inputs=union,
                            watchdog_checks=checks)
    grades.select_all(stage.lower(), entries, union)
    return seal, [*receipts, OUT / (stage + "_SEAL.json"), OUT / (stage + "_DECISIONS.json")]


def grade(stage, seal, entries, keys, *, shuffle=None, minimum_passes=3):
    decisions = read(OUT / (stage + "_DECISIONS.json"))["cases"]
    grades = previous.grade_module()
    pools = {tag: grades.solution_pool(entries[tag], arms) for tag, arms in seal["union_inputs"].items()}
    verdicts = grades.grade_all(pools, decisions, keys, inputs.MINIMUM)
    for tag, checks in seal["watchdog_checks"].items():
        for arm, check in checks.items():
            if not check["admitted"] and seal["cases"][tag][arm]["output"]:
                pool = grades.solution_pool(entries[tag], {arm: seal["cases"][tag][arm]})
                report = grades.grade_all({tag: pool}, {tag: dict(decisions[tag], C1=None)}, keys,
                                          inputs.MINIMUM)[tag]["arms"][arm]
                verdicts[tag]["arms"][arm].update(report, eligible_for_union=False)
    count = sum(row["passed"] for row in verdicts.values())
    wrong = sum(row["C1"] is not None and not row["passed"] for tag, row in verdicts.items() if tag in keys)
    for tag, row in verdicts.items():
        best = max((arm["best_correct"] for arm in row["arms"].values() if arm["best_correct"] is not None),
                   default=None)
        row["best_correct"] = best
        row["miss"] = None if tag not in keys or row["passed"] else (
            "selection" if best is not None and best >= inputs.MINIMUM else "search")
    silent = None
    if shuffle:
        null = verdicts[shuffle]
        complete = len(null["arms"]) == 2 and all(arm["evaluable"] for arm in null["arms"].values())
        null["certificates"] = sum(arm["certificates"] for arm in null["arms"].values())
        silent = complete and null["C1"] is None and null["certificates"] == 0
        null["null_silent"] = silent
        null["evaluable"] = complete
    passed = count >= minimum_passes and (shuffle is None or silent)
    if shuffle:
        passed = passed and not wrong
    return dict(status="PASS" if passed else "FAIL", cases=verdicts, c1_passes=count,
                wrong_picks=wrong, null_silent=silent)


def publish(names, message, extra=()):
    paths = [OUT / f"{name}.json" for name in names] + list(extra)
    run.publish(paths, message)
    for path in paths:
        run.published(path)


def pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    run.published(FREEZE)
    stage("STAGE1", order=PILOT, freeze=pin(FREEZE))
    entries = read(OUT / "OPENED_ROOTS.json")["cases"]
    seal, receipts = search("PILOT", PILOT, entries)
    publish(("STAGE1_START",), "Seal step 1525 Noita pilot pools and C1 decisions", receipts)
    watch.checkpoint("STAGE1", **grade("PILOT", seal, entries, opened_keys(), minimum_passes=1))


def development():
    from k391_1525_pins import panel, truth_removed

    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    # If time forces a drop, the shuffle is always last.
    stage("STAGE2", order=DEV)
    entries = read(OUT / "OPENED_ROOTS.json")["cases"]
    packets = read(OUT / "OPENED_PACKETS.json")["cases"]
    labels = DEV
    if previous.remaining() < 3 * CAP + watch.RESERVE:
        if previous.remaining() < 2 * CAP + watch.RESERVE:
            raise TimeoutError("Awake limit prevents two remaining development plants")
        labels = DEV[:-1]
    if generator.NULL in labels:
        control = read(BASE / "CONTROL_INPUTS.json")
        entries.update(prepare_roots("DEV_NULL", packets, (generator.NULL,), control, WORK / "root_export"))
    seal, receipts = search("DEV", labels, entries, prior=read(OUT / "PILOT_SEAL.json"))
    publish(("STAGE1", "STAGE2_START", *(("DEV_NULL_ROOTS",) if generator.NULL in labels else ())),
            "Seal step 1525 Noita development union and C1 decisions", receipts)
    decision = read(OUT / "DEV_DECISIONS.json")["cases"]
    repairs = panel("DEV", entries, seal, decision, SOLVER)
    keys = opened_keys()
    shuffle = generator.NULL if generator.NULL in labels else None
    union_grade = grade("DEV", seal, entries, keys, shuffle=shuffle)
    repaired_grade = repairs.grade(keys)
    controls, omitted = truth_removed(repairs, keys, SOLVER)
    passes, wrong, silent, combined = result_after_pins(union_grade, repaired_grade)
    null = union_grade["cases"].get(generator.NULL, {})
    complete = (bool(null.get("evaluable") or null.get("certificates")) and not omitted
                and all(row["evaluable"] for row in repaired_grade.values()))
    complete = complete and all(row["evaluable"] for row in controls.values())
    control_wrong = sum(row["wrong_pick"] for row in controls.values())
    passed = complete and passes >= 3 and not wrong and silent and not control_wrong
    watch.checkpoint("STAGE2", status="PASS" if passed else "FAIL" if complete else "INCOMPLETE",
                     union=union_grade, after_pins=repaired_grade, combined=combined,
                     selected_passes=passes, wrong_picks=wrong,
                     null_silent=silent, truth_removed=controls, truth_removed_wrong_picks=control_wrong,
                     truth_removed_omitted=omitted, shuffle_omitted=shuffle is None)


def result_after_pins(union_grade, repaired_grade):
    combined = {}
    for tag, row in union_grade["cases"].items():
        if tag not in generator.PLANTS:
            continue
        repair = repaired_grade.get(tag)
        pick = repair["pick"] if repair else row["C1"]
        best = max((score for score in (row["best_correct"], repair["pinned_best"] if repair else None)
                    if score is not None), default=None)
        passed = repair["qualifies"] if repair else row["passed"]
        miss = None if passed else ("selection" if best is not None and best >= inputs.MINIMUM else "search")
        combined[tag] = dict(pick=pick, best=best, passed=passed, miss=miss, wrong_pick=bool(pick and not passed))
    passes = sum(row["passed"] for row in combined.values())
    wrong = sum(row["wrong_pick"] for row in combined.values())
    null = repaired_grade.get(generator.NULL)
    silent = union_grade["null_silent"] and (null is None or (null["pick"] is None and null["ressolve_texts"] == 0))
    return passes, wrong, silent, combined


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("preflight", "pilot", "dev", "fresh", "fresh-handoff", "run"))
    action = parser.parse_args().action
    setup()
    from k391_1525_pins import verify_settings

    if action == "fresh-handoff":
        from k391_1525_fresh import handoff
        handoff()
        return
    if previous.remaining() <= watch.RESERVE:
        raise TimeoutError("Four-hour awake budget exhausted")
    current = action
    try:
        with previous.deadline(previous.remaining() - 15):
            if action in ("fresh", "run"):
                from k391_1525_fresh import prepare
            if action == "preflight" or (action == "run" and not (OUT / "STAGE0.json").exists()):
                current = "stage0"
                stage0()
            if action in ("pilot", "dev", "fresh", "run"):
                verify_settings()
            if action in ("pilot", "run"):
                current = "stage1"
                pilot()
                if read(OUT / "STAGE1.json")["status"] != "PASS":
                    return
            if action in ("dev", "run"):
                current = "stage2"
                development()
                if read(OUT / "STAGE2.json")["status"] != "PASS":
                    return
            if action in ("fresh", "run"):
                current = "stage3"
                prepare()
    except (Exception, KeyboardInterrupt) as error:
        watch.checkpoint(current.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise


if __name__ == "__main__":
    import sys

    sys.modules[WRAPPER.stem] = sys.modules[__name__]
    main()
