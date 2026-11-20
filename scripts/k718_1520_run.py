"""Run the frozen two-engine Noita practice union with shorter known prefixes."""
from fractions import Fraction
from pathlib import Path
import shutil
import sys

import kn25_1493_fresh as generator
import kn25_1493_inputs as inputs
import kn25_1493_run as run
import kn25_1493_watch as watch
import kn25_1498_fresh as previous
from lb1394_common import LENGTHS, READERS, awake
from sc1409_replay_io import pin, read, verify, write

WORK = Path("generated/k718_1520")
OUT = Path("results/known718_1520_20261120")
BASE = previous.HISTORY
OPENED = previous.OUT
SOLVER = (WORK / "fresh_solver").resolve()
HISTORICAL_PACKETS = previous.PACKETS
HISTORICAL_PLAN = previous.PLAN
FRACTION = Fraction(7, 18)
BASE_PREFIXES = inputs.PREFIXES
CAP = 1200
PILOT = ("fresh_en1", "fresh_fi0")
DEV = ("fresh_fi1", "fresh_en0", generator.NULL)
WRAPPER = Path(__file__).relative_to(Path.cwd())
CHECKS = WRAPPER.with_name("k718_1520_checks.py")
FROZEN_DIFF = dict(
    rounding="round(Fraction(7, 18) * length) replaces round(Fraction(2, 5) * length)",
    opened_packets="Shorten only the crib on the four plants and the historical shuffle.",
    new_roots="Use the pinned root exporter on the shortened prefixes.",
    engine_and_selector_source_changes=0,
    frozen_search="1498 arm admission, lazy-then-E+P union and C1",
    orchestration="Use step-local paths and the 1520 pilot, dev and fresh admission rules.",
)


def prefix_sizes(lengths):
    return tuple(round(FRACTION * n) for n in lengths)


PREFIXES = prefix_sizes(LENGTHS)


def setup():
    previous.WORK, previous.OUT, previous.SOLVER = WORK, OUT, SOLVER
    previous.setup_run()  # In particular, kill only the owned child, never a process group.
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


def opened_panel():
    sealed = read(HISTORICAL_PACKETS)
    packets = {}
    assert all(short < long for short, long in zip(PREFIXES, BASE_PREFIXES, strict=True))
    for tag, packet in sealed["cases"].items():
        assert tuple(row.index(None) for row in packet["crib"]) == BASE_PREFIXES
        trimmed = inputs.reframe(packet["crib"])
        for short, long, crib, old in zip(PREFIXES, BASE_PREFIXES, trimmed, packet["crib"], strict=True):
            assert crib[:short] == old[:short] and all(x is not None for x in old[:long])
            assert crib[short:] == [None] * (len(old) - short)
        packets[tag] = dict(packet, crib=trimmed)
    parent, null = (packets[tag] for tag in ("fresh_en0", generator.NULL))
    assert parent["crib"] == null["crib"]
    for a, b, known in zip(parent["ciphertext"], null["ciphertext"], PREFIXES, strict=True):
        assert a[:known] == b[:known] and a[known:] != b[known:]
        assert sorted(a[known:]) == sorted(b[known:])
    return packets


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


def stage0():
    watch.checkpoint("STAGE0_START", status="RUNNING")
    control, binary, commitments = verify_frozen()
    packets = opened_panel()
    keys = opened_keys()
    answer_specs = {}
    for tag, key in keys.items():
        path = WORK / "answers" / f"{tag}.json"
        write(path, key)
        path.chmod(0o600)
        answer_specs[tag] = dict(answer=pin(path))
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
    assert all(results[job.name]["status"] == "SAT" for job in jobs[2:])
    watch.checkpoint("STAGE0", status="PASS", commitments=commitments,
                     baseline_prefixes=BASE_PREFIXES, prefixes=PREFIXES, known=sum(PREFIXES),
                     strict_prefixes=9, opened_answer_commitments=read(HISTORICAL_PACKETS)["answer_sha256"],
                     frozen_diff=FROZEN_DIFF,
                     results=results, timing=timing)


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
            if not check["admitted"]:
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
        silent = null["C1"] is None and null["readable"] == 0
        null["null_silent"] = silent
    passed = count >= minimum_passes and (shuffle is None or silent)
    if stage == "DEV":
        passed = passed and not wrong
    return dict(status="PASS" if passed else "FAIL", cases=verdicts, c1_passes=count,
                wrong_picks=wrong, null_silent=silent)


def pilot():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    watch.checkpoint("STAGE1_START", status="RUNNING", order=PILOT, frozen_diff=FROZEN_DIFF,
                     seconds_per_engine=CAP, text_cap_per_engine=run.TEXT_CAP, selector_minimum=inputs.MINIMUM,
                     prefixes=PREFIXES, known=sum(PREFIXES), total=inputs.TOTAL)
    entries = read(OUT / "OPENED_ROOTS.json")["cases"]
    seal, receipts = search("PILOT", PILOT, entries)
    run.publish([WRAPPER, CHECKS, *(OUT / f"{name}.json" for name in
                ("START", "STAGE0_START", "OPENED_ROOTS", "STAGE0", "STAGE1_START")), *receipts],
                "Seal step 1520 seven-eighteenths Noita pilot outputs")
    for path in receipts:
        run.published(path)
    watch.checkpoint("STAGE1", **grade("PILOT", seal, entries, opened_keys(), minimum_passes=1))


def development():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    # Reserve the full development panel before deciding whether fresh is a handoff.
    skip = previous.remaining() < 3 * CAP + 300 + watch.RESERVE
    labels = ("fresh_fi1", generator.NULL) if skip else DEV
    watch.checkpoint("STAGE2_START", status="RUNNING", order=labels, provisional=skip)
    control = read(BASE / "CONTROL_INPUTS.json")
    entries = read(OUT / "OPENED_ROOTS.json")["cases"]
    entries.update(prepare_roots("DEV_NULL", opened_panel(), (generator.NULL,), control, WORK / "root_export"))
    seal, receipts = search("DEV", labels, entries, prior=read(OUT / "PILOT_SEAL.json"))
    run.publish([OUT / f"{name}.json" for name in ("STAGE1", "STAGE2_START", "DEV_NULL_ROOTS")] + receipts,
                "Seal step 1520 seven-eighteenths Noita development outputs")
    for path in receipts:
        run.published(path)
    verdict = grade("DEV", seal, entries, opened_keys(), shuffle=generator.NULL)
    if skip:
        verdict["status"] = "PROVISIONAL"
    watch.checkpoint("STAGE2", **verdict)


def main(action):
    setup()
    if previous.remaining() <= watch.RESERVE:
        raise TimeoutError("Four-hour awake budget exhausted")
    actions = {"preflight": stage0, "pilot": pilot, "dev": development}
    try:
        with previous.deadline(previous.remaining() - 15):
            actions[action]()
    except (Exception, KeyboardInterrupt) as error:
        watch.checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise


if __name__ == "__main__":
    main(*sys.argv[1:])
