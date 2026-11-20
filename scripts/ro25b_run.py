"""Run the frozen two-fifths puzzle union, then verify sealed picks."""
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import shutil
import sys
import time

from cl1466_engine import load_case
from ds1484_packets import replay
import kn25_1493_grade as frozen
from ro25_inputs import LAYOUTS, LENGTHS, NULL, PREFIXES, from_data, menu, opened_answer
from ro25b_refute import refute
from ro25b_roots import prepare
from ro25b_runtime import (
    GIB, HARD, OUT, PYTHON, ROOT, WORK, Job, awake, checked, checkpoint, committed, git, pair_jobs, pin,
    publish, read, remaining, setup, supervise, write,
)
from sc1409_replay_io import text_hash

ENGINE = ROOT / "scripts/ro25b_engine.py"
C1_TABLES = ROOT / "generated/ro25_1504/assets"
ORDER = (NULL, "en0", "fi0", "en1", "fi1")
CAP = 1200
LIMIT = 400
MINIMUM = 1007


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    predecessor = ROOT / "results/readersoff25_1504_20261120/FREEZE.json"
    committed(predecessor, "191ea3c10")
    archive = read(predecessor)
    paths = sorted((ROOT / "scripts").glob("ro25b_*.py"))
    protocol = checkpoint(
        "FREEZE", status="FROZEN", source_1504=pin(predecessor), union_revision="67c0e5b66",
        source_1493=pin(ROOT / "results/known25_1493_20261120/FREEZE.json"),
        source_family=pin(ROOT / "results/layoutfam_1458_20261119/FAMILY.json"),
        c1_guards=pin(frozen.c1.GUARDS), c1_tables=[pin(p) for p in sorted(C1_TABLES.glob("*.bin"))],
        upstream_helpers=[pin(ROOT / "scripts" / name) for name in (
            "ro1475_sources.py", "sg1470_packets.py", "lf1458_family.py",
            "fg1389_run.py", "kn25_1493_grade.py", "pf1474_select.py", "lf1458_grade.py")],
        code=[pin(path) for path in paths], dev_roots=pin(OUT / "DEV_ROOTS.json"),
        dev_survivors={label: list(entries) for label, entries in read(OUT / "DEV_ROOTS.json").items()},
        order=ORDER, settings=archive["engines"], union=archive["union"], c1=archive["c1"],
        lengths=LENGTHS, known_prefixes=PREFIXES, known=sum(PREFIXES), total=sum(LENGTHS),
        cards=29, readers="family F withheld", solver_seconds=CAP, text_limit=LIMIT, workers=2,
        watchdog_bytes=4*GIB, disk_floor_bytes=6*GIB, root_seconds=90,
        cutoff=archive["eligibility"], require_no_wrong_layout_pick=True,
        fresh_min_start_seconds=9000, synthetic_only=True)
    assert len(protocol["c1_tables"]) == 4
    receipts = [OUT / (name + ".json") for name in
                ("START", "STAGE0_START", "DEV_ROOTS", "CLAUSE_STREAMS", "STAGE0", "FREEZE")]
    retry = OUT / "STAGE0_RETRY.json"
    if retry.exists():
        receipts.append(retry)
    return publish([*paths, *receipts], "Freeze guarded two-fifths Noita puzzle union")


def check_freeze():
    git("fetch", "origin", "main")
    path = OUT / "FREEZE.json"
    revision = committed(path, "origin/main")
    protocol = read(path)
    adapter = OUT / "IO_ADAPTER.json"
    amended = {}
    if adapter.exists():
        committed(adapter, "origin/main")
        amended = {row["path"]: row for row in read(adapter)["code"]}
    for spec in protocol["code"]:
        path = spec["path"]
        if path in amended:
            relative = Path(path).relative_to(ROOT)
            assert sha256(git("show", f"{revision}:{relative}")).hexdigest() == spec["sha256"]
        checked(amended.get(path, spec))
    for spec in [*protocol["upstream_helpers"], *protocol["c1_tables"], protocol["c1_guards"],
                 protocol["source_family"], protocol["source_1493"], protocol["dev_roots"]]:
        checked(spec)
    audit = read(OUT / "STAGE0.json")
    for spec in audit["dependencies"] + audit["refuter_and_tables"]["code"]:
        checked(spec)
    for row in audit["refuter_and_tables"]["copies"]:
        checked(row["local"])
    return revision


def jobs(entry, directory):
    packet, root = checked(entry["packet"]), checked(entry["root"])
    directory.mkdir(parents=True, exist_ok=True)
    launches = []
    arms = {}
    for arm in frozen.ENGINES:
        dest = directory / f"{arm}.json"

        def command(start, arm=arm, dest=dest):
            return [PYTHON, "-B", ENGINE, arm, packet, root, dest, start+CAP-.8, LIMIT, start]

        worker = directory / arm
        if not (worker / "child.json").is_file():
            launches.append((arm, Job(worker, CAP, command, isolated=True)))
        else:
            timing = read(worker / "child.json")
            assert timing["reaped"] and timing["watchdog"] != "SUPERVISOR_CLEANUP"
            assert timing["returncode"] == 0 or timing["watchdog"]
            arms[arm] = timing
    if launches:
        arms.update(zip((name for name, _ in launches), pair_jobs(*(job for _, job in launches)), strict=True))
    results = {}
    for arm in frozen.ENGINES:
        timing = arms[arm]
        dest = directory / f"{arm}.json"
        assert dest.is_file() or timing["watchdog"]
        results[arm] = dict(output=pin(dest) if dest.is_file() else None,
                            timing=dict(timing, budget_seconds=CAP,
                                        watchdog="time" if timing["watchdog"] == "AWAKE_TIMEOUT"
                                        else timing["watchdog"]))
    return results


def pooled(entries, seals):
    """Use frozen per-layout scoring, then its encounter order across layouts."""
    frozen.WORK = C1_TABLES.parent
    # The original grader loaded floor-reader text packets. Preserve the
    # explicit layout in the JSON adapter before using the same pool and C1.
    frozen.parse = load_case
    by_layout, distinct, sample = {}, {}, None
    for layout, entry in entries.items():
        if entry["root_state"] != "ROOT_COMPLETE":
            continue
        pool, stats = frozen.solution_pool(entry, seals[layout])
        by_layout[layout] = (pool, stats)
        sample = pool
        for row in pool.entries:
            if row["flat"] in distinct:
                distinct[row["flat"]]["also_layouts"].append(layout)
            else:
                distinct[row["flat"]] = dict(row, rank=len(distinct)+1, layout=layout, also_layouts=[])
    union = frozen.c1.Pool(sample.packet, sample.case, list(distinct.values()), {}) if sample else None
    return union, by_layout


def decide(entries, seals, folder):
    union, _ = pooled(entries, seals)
    if union is None:
        return dict(C1=None, rule="abstain", distinct=0, readable=0)
    choice, rule = frozen.c1.choose_c1(union, frozen.c1.ranked(union))
    folder.mkdir(parents=True, exist_ok=True)
    pick = frozen.pick_record(choice, folder)
    if pick is not None:
        pick.update(layout=choice["layout"], also_layouts=choice["also_layouts"])
    return dict(C1=pick, rule=rule, distinct=len(union.entries),
                readable=sum(row["old4"] >= frozen.FLOOR for row in union.entries))


def score(output, entries, seals, decisions, answers):
    cases = {}
    for label in ORDER:
        true, puzzle, key = answers.get(label, (None, None, None))
        decision = decisions[label]
        union, layouts = pooled(entries[label], seals[label])
        reference = replay(puzzle, key) if key is not None else None
        by_layout = {}
        for layout, (pool, stats) in layouts.items():
            for arm, item in stats.items():
                rows = [row for row in pool.entries if arm in row["engines"]]
                item["readable"] = sum(row["old4"] >= frozen.FLOOR for row in rows)
                item["best_correct"] = max(
                    (sum(x == y for x, y in zip(reference, row["flat"], strict=True)) for row in rows),
                    default=None) if reference is not None else None
            by_layout[layout] = stats
        pick = decision["C1"]
        wrong = pick is not None and true is not None and pick["layout"] != true
        if pick is not None:
            case = load_case(checked(entries[label][pick["layout"]]["packet"]))
            candidate = read(checked(pick["witness"]))
            plain = replay(case.packet(), candidate)
            assert frozen.c1.verify_key(case, candidate) == plain
            assert text_hash(candidate["plaintext"]) == pick["text_sha256"]
            if reference is not None:
                residuals = [i for i, (x, y) in enumerate(zip(plain, reference, strict=True)) if x != y]
                pick = dict(pick, correct=len(reference)-len(residuals),
                            residuals=residuals, ciphertext_equivalent=True)
        complete = all(entry["root_state"] == "UNSAT" or
                       (entry["root_state"] == "ROOT_COMPLETE" and len(by_layout[layout]) == 2)
                       for layout, entry in entries[label].items())
        silent = complete and pick is None and decision["readable"] == 0 and all(
            arm["evaluable"] for stats in by_layout.values() for arm in stats.values())
        cases[label] = dict(C1=pick, C1_rule=decision["rule"], true_layout=true,
                            wrong_layout_pick=wrong, distinct=decision["distinct"],
                            readable=decision["readable"], search_complete=complete,
                            passed=bool(pick and reference is not None and not wrong and pick["correct"] >= MINIMUM),
                            null_silent=silent if key is None else None, layouts=by_layout,
                            survivors=list(entries[label]))
    successes = sum(row["passed"] for row in cases.values())
    wrong = sum(row["wrong_layout_pick"] for row in cases.values())
    ready = (successes >= 3 and cases[NULL]["null_silent"] and wrong == 0 and
             all(row["search_complete"] for row in cases.values()))
    return checkpoint(output, status="PASS" if ready else "FAIL", successes=successes,
                      wrong_layout_picks=wrong, shuffle_silent=cases[NULL]["null_silent"], cases=cases)


def solve_panel(stage, entries):
    results, decisions = {}, {}
    paths = []
    for label in ORDER:
        case_seal = OUT / f"{stage.upper()}_{label.upper()}_SEAL.json"
        paths.append(case_seal)
        folder = WORK / stage / "search" / label
        if case_seal.is_file():
            sealed = read(case_seal)
            for arms in sealed["engines"].values():
                for arm in arms.values():
                    if arm["output"]:
                        checked(arm["output"])
            if sealed["decision"]["C1"]:
                checked(sealed["decision"]["C1"]["witness"])
        else:
            arms = {layout: jobs(entry, folder / layout)
                    for layout, entry in entries[label].items() if entry["root_state"] == "ROOT_COMPLETE"}
            decision = decide(entries[label], arms, folder / "C1")
            sealed = checkpoint(case_seal.stem, status="SEALED", engines=arms, decision=decision)
        results[label], decisions[label] = sealed["engines"], sealed["decision"]
    path = OUT / f"{stage.upper()}_OUTPUTS.json"
    write(path, dict(cases=[pin(p) for p in paths], roots=pin(OUT / f"{stage.upper()}_ROOTS.json")))
    extra = [OUT / f"{stage.upper()}_ROOTS.json", OUT / f"{stage.upper()}_START.json"]
    if stage == "fresh":
        extra.append(OUT / "FRESH_CENSUS.json")
    return publish([*paths, *extra, path], f"Seal READERSOFF25B {stage} pools and C1 decisions")


def sealed_panel(stage):
    git("fetch", "origin", "main")
    path = OUT / f"{stage.upper()}_OUTPUTS.json"
    revision = committed(path, "origin/main")
    seal = read(path)
    committed(checked(seal["roots"]), "origin/main")
    entries = read(checked(seal["roots"]))
    results, decisions = {}, {}
    for label, spec in zip(ORDER, seal["cases"], strict=True):
        detail = checked(spec)
        committed(detail, "origin/main")
        results[label], decisions[label] = (read(detail)[k] for k in ("engines", "decision"))
    return revision, entries, results, decisions


def dev():
    freeze_rev = check_freeze()
    checkpoint("DEV_START", status="SOLVING", freeze_commit=freeze_rev)
    solve_panel("dev", read(OUT / "DEV_ROOTS.json"))
    revision, entries, results, decisions = sealed_panel("dev")
    checkpoint("DEV_GRADE_START", status="OPENING_SEALED_OUTPUTS", outputs_commit=revision)
    family = {row["id"]: row for row in menu()}
    answers = {}
    for label, layout in LAYOUTS.items():
        case = load_case(checked(entries[label][layout]["packet"]))
        answers[label] = (layout, case.packet(), opened_answer(label, case, family)[0])
    score("DEV_GRADE", entries, results, decisions, answers)


def fresh_roots(inputs):
    layouts = menu()
    index = {row["id"]: row for row in layouts}

    def scan(labels):
        cases = {}
        for label in labels:
            case = from_data(inputs[label])
            folder = WORK / "fresh" / "census" / label
            result = yield from refute(case, layouts, folder)
            cases[label] = dict(survivors=result["survivors"], seconds=result["awake_seconds"],
                                statuses=dict(Counter(row["status"] for row in result["rows"])),
                                summary=pin(folder / "summary.json"))
        return cases

    first, second = supervise(scan(ORDER[::2]), scan(ORDER[1::2]))
    census = first | second
    checkpoint("FRESH_CENSUS", status="COMPLETE", cases=census)

    def roots(labels):
        entries = {}
        for label in labels:
            entries[label] = {}
            for layout in census[label]["survivors"]:
                entry = yield from prepare(from_data(inputs[label]), index[layout],
                                           WORK / "fresh" / "roots" / label / layout)
                entries[label][layout] = entry
        return entries

    first, second = supervise(roots(ORDER[::2]), roots(ORDER[1::2]))
    entries = first | second
    write(OUT / "FRESH_ROOTS.json", entries)
    return entries


def fresh():
    from ro25b_fresh import open_answers, read_inputs

    assert read(OUT / "DEV_GRADE.json")["status"] == "PASS"
    freeze_rev = check_freeze()
    inputs_rev, inputs = read_inputs()
    checkpoint("FRESH_START", status="SOLVING", freeze_commit=freeze_rev, packets_commit=inputs_rev)
    roots_path = OUT / "FRESH_ROOTS.json"
    entries = read(roots_path) if roots_path.exists() else fresh_roots(inputs)
    solve_panel("fresh", entries)
    revision, entries, results, decisions = sealed_panel("fresh")
    checkpoint("FRESH_GRADE_START", status="OPENING_SEALED_OUTPUTS", outputs_commit=revision)
    answers = open_answers()
    score("FRESH_GRADE", entries, results, decisions, answers)


def through_gate():
    from ro25b_fresh import prepare as prepare_fresh

    dev()
    if read(OUT / "DEV_GRADE.json")["status"] == "PASS":
        prepare_fresh()
        if not read(OUT / "FRESH_PREPARED.json")["handoff"]:
            fresh()


def after_preflight():
    freeze()
    through_gate()


def resume_fresh():
    assert (OUT / "FRESH_HANDOFF.md").is_file()
    clock = WORK / "handoff-start.json"
    if not clock.exists():
        start = awake()
        write(clock, dict(start_awake=start, deadline_awake=start + HARD,
                          utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                          free_bytes=shutil.disk_usage(WORK).free))
    os.environ["RO25B_HANDOFF_CLOCK"] = str(clock)
    fresh()


if __name__ == "__main__":
    from ro25b_fresh import prepare as prepare_fresh

    setup()
    action, = sys.argv[1:]
    try:
        {"run": after_preflight, "freeze": freeze, "dev": dev, "continue-dev": through_gate,
         "prepare-fresh": prepare_fresh,
         "fresh": fresh, "resume-fresh": resume_fresh}[action]()
    except Exception as error:
        checkpoint("RUN_ERROR", status="ERROR", stage=action, error=repr(error))
        raise
