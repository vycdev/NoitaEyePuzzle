"""Run the preregistered synthetic move ladder and conditional type split."""
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys

import kn25_1493_grade as grade
from kn25_1498_fresh import arm_admission
from mc1533_assume import TYPE_NAMES, move_type
from mc1533_common import (
    CAP, DEV, HIT, LABELS, MANIFEST, MINIMUM, MISSES, NULL, OUT, RESERVE,
    ROOT, RUNG, SCRIPTS, TEXTS, WORK, batch, checkpoint, compact_timing,
    job, output, pin, read, remaining, setup, write,
)
from sc1409_sat import SEED

PILOT_SEED = 1533001
BASE_CAP = 1200
STAGE2_ORDER = (*MISSES, NULL, *DEV)
LADDER_PATH = OUT / "LADDER.json"
CUBES_PATH = OUT / "CUBES.json"


def save_certificate_pool(name, records):
    path = WORK / "retained" / f"{name}.json.gz"
    data = json.dumps(records, separators=(",", ":")).encode()
    path.write_bytes(gzip.compress(data, compresslevel=5, mtime=0))
    return pin(path.relative_to(ROOT))


def grade_pool(spec, pool, arms):
    # Decide before loading the opened evaluator key.
    picked, rule = grade.c1.choose_c1(pool, grade.c1.ranked(pool))
    truth = None
    if not spec["null"]:
        truth = grade.replay(pool.case.packet(), read(spec["answer"]["path"]))

    def correct(row):
        return sum(a == b for a, b in zip(truth, row["flat"], strict=True)) if truth is not None else None

    best = max((correct(row) for row in pool.entries), default=None) if truth is not None else None
    c1 = correct(picked) if picked else None
    complete = all(row["evaluable"] for row in arms.values())
    if picked:
        assert grade.c1.verify_key(pool.case, picked["witness"]) == picked["flat"]
    return dict(
        arms=arms, distinct=len(pool.entries), complete=complete, best_correct=best,
        readable=sum(row["old4"] >= grade.FLOOR for row in pool.entries),
        c1_correct=c1, c1_hash=picked["text_sha256"] if picked else None, c1_rule=rule,
        c1_residuals_certified=1027-c1 if c1 is not None else None,
        qualified_certificate=best is not None and best >= MINIMUM,
        passed=c1 is not None and c1 >= MINIMUM,
        wrong_pick=bool(picked and (c1 is None or c1 < MINIMUM)),
    )


def assume_job(name, spec, pins, cap, seed):
    given = WORK / "inputs" / f"{name}.pins.json"
    write(given, pins)
    return job(name, cap, lambda began: [
        SCRIPTS / "mc1533_assume.py", spec["packet"]["path"], spec["root"]["path"], output(name),
        began + cap - .8, TEXTS, began, seed, given,
    ])


def stock_job(name, spec, arm):
    packet, root = spec["packet"]["path"], spec["root"]["path"]

    def command(began):
        deadline = began + BASE_CAP - .8
        if arm == "lazy":
            return [SCRIPTS / "kn25_1493_lazy.py", "solve", "B", packet, root,
                    output(name), deadline, TEXTS, began, "adaptive"]
        return [SCRIPTS / "kn25_1493_eager.py", packet, root,
                output(name), deadline, TEXTS, began, "E+P"]

    return job(name, BASE_CAP, command, observe_lazy=arm == "lazy")


def seal(task, timing):
    path = output(task.name)
    return dict(output=pin(path) if path.is_file() else None, timing=timing)


def single(spec, task, timing, pins=None, *, arm="eager"):
    if timing is None:
        return None, dict(status="TIME_OR_DISK_LIMIT", evaluable=False), None
    entry = seal(task, timing)
    pool, arms = grade.solution_pool(spec, {arm: entry})
    if pins is not None:
        for record in pool.entries:
            moves = record["witness"]["T"]
            for letter, value in pins:
                assert (moves[letter] if isinstance(value, list) else move_type(moves[letter])) == value
    stats = arms[arm]
    stats["timing"] = compact_timing(timing)
    if pool.entries:
        raw = read(entry["output"]["path"])
        startup = raw["solver_startup_seconds"]
        records = [row for row in raw["certificates"]
                   if row["seconds"] + startup <= timing["budget_seconds"]
                   and row["peak_rss_bytes"] < 4 * grade.GIB]
        stats["certificate_archive"] = save_certificate_pool(task.name, records)
    return pool, stats, entry


def ladder_name(label, kind, k):
    return f"{label}-{kind}{k}"


def oracle_pins(spec, kind, k):
    moves = read(spec["answer"]["path"])["T"]
    return [(x, move_type(moves[x]) if kind == "T" else moves[x])
            for x, _ in spec["frequent"][:k]]


def run_ladder(specs, rows, requests, *, keep_seconds=0):
    by_name = {}

    def tasks():
        for label, kind, k, seed, pilot in requests:
            name = "pilot" if pilot else ladder_name(label, kind, k)
            if name in rows or remaining() < CAP + RESERVE + keep_seconds:
                continue
            pins = oracle_pins(specs[label], kind, k)
            by_name[name] = (label, kind, k, seed, pins)
            yield assume_job(name, specs[label], pins, CAP, seed)

    def completed(task, timing):
        label, kind, k, seed, pins = by_name[task.name]
        spec = specs[label]
        pool, stats, _ = single(spec, task, timing, pins)
        row = dict(label=label, kind=kind, k=k, seed=seed, letters=[x for x, _ in pins],
                   types=[TYPE_NAMES[value if kind == "T" else move_type(value)] for _, value in pins])
        if pool is not None:
            row.update(grade_pool(spec, pool, {"eager": stats}))
        else:
            row.update(arms={"eager": stats}, complete=False, qualified_certificate=False, passed=False)
        rows[task.name] = row
        write(LADDER_PATH, rows)
        print(task.name, stats.get("status"), stats.get("certificates"), row.get("best_correct"),
              row.get("c1_correct"), flush=True)

    batch(tasks(), completed)


def requests(labels, rungs, kinds=("T", "M")):
    return [(label, kind, k, SEED, False) for k in rungs for kind in kinds for label in labels]


def ladder_summary(rows):
    def qualified(label, kind, k, field="qualified_certificate"):
        return rows.get(ladder_name(label, kind, k), {}).get(field, False)

    return dict(
        minimum={label: {kind: next((k for k in RUNG if qualified(label, kind, k)), None)
                         for kind in ("T", "M")} for label in MISSES},
        c1_minimum={label: {kind: next((k for k in RUNG if qualified(label, kind, k, "passed")), None)
                            for kind in ("T", "M")} for label in MISSES},
        joint={kind: next((k for k in RUNG if all(qualified(label, kind, k) for label in MISSES)),
                          None) for kind in ("T", "M")},
        neither_m5=all(rows.get(ladder_name(label, "M", 5), {}).get("complete")
                       and not qualified(label, "M", 5) for label in MISSES),
        incomplete=[ladder_name(label, kind, k) for label, kind, k, *_ in requests(LABELS, RUNG)
                    if not rows.get(ladder_name(label, kind, k), {}).get("complete")],
    )


def cube_group(specs, k, labels, prior):
    cube_count = 3 ** k
    cap = 2 * BASE_CAP / cube_count
    tasks, settings = [], {}
    for label in labels:
        spec = specs[label]
        letters = [x for x, _ in spec["frequent"][:k]]
        for choices in product(range(3), repeat=k):
            pins = list(zip(letters, choices, strict=True))
            name = label + "-cube-" + "".join(map(str, choices))
            tasks.append(assume_job(name, spec, pins, cap, SEED))
            settings[name] = label, "cube", pins
        if label in DEV:
            for arm in grade.ENGINES:
                name = f"{label}-union-{arm}"
                tasks.append(stock_job(name, spec, arm))
                settings[name] = label, arm, None

    timings = {}

    def completed(task, timing):
        label, arm, pins = settings[task.name]
        engine = "eager" if arm == "cube" else arm
        _, stats, entry = single(specs[label], task, timing, pins, arm=engine)
        timings[task.name] = stats, entry
        compact = dict(stats, label=label, arm=arm)
        if pins is not None:
            compact["types"] = [TYPE_NAMES[value] for _, value in pins]
        prior[task.name] = compact
        write(CUBES_PATH, prior)
        print(task.name, stats.get("status"), stats.get("certificates"), flush=True)

    batch(tasks, completed)
    results = {}
    for label in labels:
        arms, unique, base = {}, {}, {}
        spec = specs[label]
        for task in tasks:
            root_label, arm, _ = settings[task.name]
            if root_label != label:
                continue
            stats, entry = timings[task.name]
            if arm != "cube":
                if entry:
                    base[arm] = entry
                continue
            arms[task.name] = stats
            if not entry:
                continue
            pool, _ = grade.solution_pool(spec, {"eager": entry})
            for row in pool.entries:
                if row["flat"] not in unique:
                    unique[row["flat"]] = row | {"rank": len(unique) + 1}
        case = grade.parse(spec["packet"]["path"])
        pooled = grade.c1.Pool(Path(spec["packet"]["path"]), case, list(unique.values()), {})
        remedy = grade_pool(spec, pooled, arms)
        row = dict(remedy=remedy, shuffle_silent=(remedy["complete"] and not remedy["readable"]
                   and not remedy["c1_hash"]) if label == NULL else None)
        if label in DEV:
            admitted, checks = arm_admission(grade, spec, base)
            union_pool, union_arms = grade.solution_pool(spec, admitted)
            union = grade_pool(spec, union_pool, union_arms)
            union["complete"] &= len(base) == 2 and all(timings[f"{label}-union-{arm}"][0]["evaluable"]
                                                        for arm in grade.ENGINES)
            row.update(union=union, union_watchdog_admission=checks)
        results[label] = row
    return results


def stage2(specs, k, later_ladder):
    checkpoint("STAGE2_START", status="RUNNING", k=k, labels=STAGE2_ORDER,
               per_cube_budget_seconds=2 * BASE_CAP / 3 ** k)
    prior = {}
    results = cube_group(specs, k, STAGE2_ORDER[:4], prior)
    write(OUT / "PAIRS.json", results)
    later_ladder()
    for label in DEV[1:]:
        ideal = 2 * BASE_CAP + 2 * BASE_CAP / 3 ** k
        if remaining() < ideal + RESERVE:
            break
        results.update(cube_group(specs, k, (label,), prior))
        write(OUT / "PAIRS.json", results)
    missed_rescued = [label for label in MISSES if results[label]["remedy"]["passed"]]
    new_rescued = [label for label in DEV if label in results and results[label]["remedy"]["passed"]
                   and results[label]["union"]["complete"] and not results[label]["union"]["passed"]]
    lost = [label for label in DEV if label in results and results[label]["union"]["passed"]
            and not results[label]["remedy"]["passed"]]
    wrong = [label for label, row in results.items() if row["remedy"]["wrong_pick"]]
    complete = all(label in results and results[label]["remedy"]["complete"]
                   and results[label].get("union", {"complete": True})["complete"] for label in STAGE2_ORDER)
    silent = results[NULL]["shuffle_silent"]
    passed = complete and len(missed_rescued + new_rescued) >= 2 and not lost and not wrong and silent
    checkpoint("STAGE2", status="PASS" if passed else "FAIL" if complete else "PARTIAL",
               k=k, archived_misses_rescued=missed_rescued, development_rescued=new_rescued,
               lost=lost, wrong_picks=wrong, shuffle_silent=silent, complete=complete,
               statuses={k: dict(cubes=v["remedy"]["complete"], union=v.get("union", {}).get("complete"))
                         for k, v in results.items()}, inputs=pin(OUT / "PAIRS.json"))


def run():
    plan = OUT / "PLAN.md"
    published = subprocess.check_output(["git", "show", f"origin/main:{plan.relative_to(ROOT)}"], timeout=40)
    assert published == plan.read_bytes()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    grade.WORK = WORK
    (WORK / "retained").mkdir(exist_ok=True)
    specs = read(MANIFEST)
    rows = read(LADDER_PATH) if LADDER_PATH.is_file() else {}
    if "pilot" not in rows:
        checkpoint("PILOT_START", status="RUNNING", root=MISSES[0], kind="M", k=3,
                   seed=PILOT_SEED, cap=CAP)
        run_ladder(specs, rows, [(MISSES[0], "M", 3, PILOT_SEED, True)])
    checkpoint("PILOT", status="COMPLETE" if rows.get("pilot", {}).get("complete") else "INCOMPLETE",
               result=rows.get("pilot"))

    checkpoint("STAGE1_START", status="RUNNING", cap=CAP, seed=SEED)
    run_ladder(specs, rows, requests(MISSES, RUNG[:-1]))
    summary = ladder_summary(rows)
    unlock = summary["joint"]["T"]
    if unlock is not None and unlock <= 3:
        run_ladder(specs, rows, requests(MISSES, (5,), ("M",)))
        reserve = 5 * BASE_CAP + 2 * BASE_CAP / 3 ** unlock
    else:
        reserve = 0
    summary = ladder_summary(rows)
    remedy = unlock is not None and unlock <= 3 and not summary["neither_m5"]

    extras = (requests((HIT, NULL), RUNG[:-1]) + requests(MISSES, (5,), ("M",))
              + requests(MISSES, (5,), ("T",)) + requests((HIT, NULL), (5,)))
    run_ladder(specs, rows, extras, keep_seconds=reserve if remedy else 0)
    summary = ladder_summary(rows)
    checkpoint("STAGE1", status="COMPLETE" if not summary["incomplete"] else "PARTIAL", **summary)
    if remedy:
        def backfill():
            run_ladder(specs, rows, extras)
            final = ladder_summary(rows)
            checkpoint("STAGE1_FINAL", status="COMPLETE" if not final["incomplete"] else "PARTIAL", **final)

        stage2(specs, unlock, backfill)
    else:
        checkpoint("STAGE2", status="SKIPPED", reason="NEITHER_M5" if summary["neither_m5"] else "NO_COMMON_T_AT_K_LE_3")


if __name__ == "__main__":
    setup()
    run()
