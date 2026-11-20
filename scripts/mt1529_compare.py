"""Pair the selected practice remedy with the frozen 1498 union and C1."""
from dataclasses import replace
from pathlib import Path
import shutil

import kn25_1493_grade as grade
from kn25_1498_fresh import arm_admission
from mt1529_common import (
    GIB, MISSES, NULL, OUT, SCRIPTS, WORK, checkpoint, job, outputs, pin, read,
    remaining, run_worker, setup, watch, write,
)
from sc1409_replay_io import native_input, parse


def pair_case(label, spec):
    language = spec["language"]
    case = parse(spec["packet"]["path"])
    packet = WORK / "inputs" / f"{label}-compare.txt"
    native_input(replace(case, lm=str(WORK / "assets" / f"lm_{language}.bin"),
                         source_model=str(WORK / "assets" / f"S_{language}.bin")), packet, 1200)
    return spec | {"packet": pin(packet)}


def actions(label, spec, selection, variable_class):
    from mt1529_hints import absent_letters

    packet, root = (spec[key]["path"] for key in ("packet", "root"))

    def stock(name, cap, arm):
        def argv(began):
            dest = outputs(name)
            deadline = began + cap - .8
            if arm == "lazy":
                return [SCRIPTS / "kn25_1493_lazy.py", "solve", "B", packet, root, dest,
                        deadline, 400, began, "adaptive"]
            return [SCRIPTS / "kn25_1493_eager.py", packet, root, dest, deadline,
                    400, began, "E+P"]
        return job(name, cap, argv, solver=True, observe_lazy=arm == "lazy")

    arms = {"union-lazy": stock(f"{label}-union-lazy", 1200, "lazy"),
            "union-eager": stock(f"{label}-union-eager", 1200, "eager")}
    if selection == "A":
        arms["remedy-0"] = stock(f"{label}-remedy-0", 3600, "eager")
    else:
        count = 2 if selection == "C" else (
            1 << len(absent_letters(parse(packet), spec["language"])))
        for i in range(count):
            arms[f"remedy-{i}"] = run_worker("remedy", f"{label}-remedy-{i}", 2400 / count,
                                             packet, root, 400, spec["language"],
                                             selection, variable_class or "-", i)
    return arms


def usable(timing, raw):
    return [row for row in raw.get("certificates", ())
            if row["seconds"] + raw["solver_startup_seconds"] <= timing["budget_seconds"]
            and row["peak_rss_bytes"] < 4 * GIB]


def merge_comparison_pools(group, spec, selected, results, label, cause):
    rows, arms = {}, {}
    admitted = {}
    eligible = 0
    for name in selected:
        task, timing = results[name]
        path = outputs(task)
        if not timing.get("reaped"):
            arms[name] = dict(status="NOT_LAUNCHED", evaluable=False, certificates=0)
            continue
        engine = "lazy" if name == "union-lazy" else "eager"
        raw = read(path) if path.is_file() else {}
        records = usable(timing, raw)
        if group == "remedy" and cause == "B" and len(records) > max(0, 400 - eligible):
            records = records[:max(0, 400 - eligible)]
            target = path.with_name(path.stem + "-eligible.json")
            write(target, dict(raw, certificates=records))
            path = target
        eligible += len(records)
        seal = {engine: dict(output=pin(path) if raw else None, timing=timing)}
        choice, reason = arm_admission(grade, spec, seal)
        pool, stats = grade.solution_pool(spec, choice)
        arms[name] = dict(stats[engine], raw_legal=len(records),
                          independent_c1_admission=reason.get(engine))
        admitted[name] = len(pool.entries)
        for row in pool.entries:
            flat = row["flat"]
            if flat not in rows:
                rows[flat] = row | {"rank": len(rows) + 1, "engines": []}
            rows[flat]["engines"].append(name)

    packet = Path(spec["packet"]["path"])
    case = parse(packet)
    pool = grade.c1.Pool(packet, case, list(rows.values()), {})
    pick, rule = grade.c1.choose_c1(pool, grade.c1.ranked(pool))
    compact = [dict(rank=row["rank"], hash=row["text_sha256"], score=row["S"],
                    arms=row["engines"]) for row in rows.values()]
    write(WORK / "outputs" / f"{label}-{group}-pool.json", compact)
    key = None if label == NULL else read(spec["answer"]["path"])
    if pick:
        witness = WORK / "outputs" / f"{label}-{group}-pick.json"
        write(witness, pick["witness"])
        assert grade.c1.verify_key(case, pick["witness"]) == pick["flat"]
    truth = (bytes(x for row in key["plaintext"] for x in row) if key else None)

    def correct(row):
        return sum(a == b for a, b in zip(row["flat"], truth, strict=True))

    grade_row = dict(arms=arms, complete=all(row["evaluable"] for row in arms.values()),
                     c1_rule=rule, distinct=len(rows), admitted_counts=admitted,
                     c1_correct=correct(pick) if pick and truth is not None else None,
                     best_correct=max(map(correct, rows.values()), default=None) if truth is not None else None,
                     c1_hash=pick["text_sha256"] if pick else None,
                     wrong_pick=bool(pick and (truth is None or correct(pick) < 1007)),
                     passed=bool(pick and truth is not None and correct(pick) >= 1007))
    grade_row["silent"] = (grade_row["complete"] and pick is None
                           and all(row.get("raw_legal") == 0 for row in arms.values())) if label == NULL else None
    return grade_row


def compare():
    trace = read(OUT / "STAGE1.json")
    cause = trace["selection"]
    assert cause in ("A", "B", "C")
    opened = read(WORK / "roots.json")
    new = read(WORK / "dev_roots.json")
    labels = (MISSES[0], "dev-en0", NULL, MISSES[1], "dev-en1", "dev-en2")
    labels += ("dev-fi0",) if "dev-fi0" in new else ()
    specs = {label: pair_case(label, (opened | new)[label]) for label in labels}
    panel = {label: actions(label, spec, cause, trace["C_class"]) for label, spec in specs.items()}
    grade.WORK = WORK
    grade.c1.ASSETS = WORK / "assets"
    checkpoint("STAGE2_START", status="RUNNING", selected=cause, labels=labels,
               arms={label: {name: task.cap for name, task in arms.items()} for label, arms in panel.items()})
    timing = {}
    scores = {}

    paired_eager_first = cause == "C" and remaining() < 43 * 60

    def prioritize(arms):
        names = list(arms)
        if paired_eager_first:
            # This preserves an unhinted E+P comparator if only two arms fit.
            return [names[1], names[2], names[0], *names[3:]]
        return names[:1] + names[2:3] + names[1:2] + names[3:]

    pending = iter((label, arm, panel[label][arm]) for label in labels
                   for arm in prioritize(panel[label]))

    def slot():
        for label, name, task in pending:
            if remaining() < task.cap + watch.RESERVE or shutil.disk_usage(WORK).free < 6 * GIB:
                result = dict(reaped=False, status="NOT_LAUNCHED", remaining=remaining())
            else:
                result = yield task
            done = timing.setdefault(label, {})
            done[name] = (task.name, result)
            if len(done) == len(panel[label]):
                scores[label] = {
                    group: merge_comparison_pools(group, specs[label],
                                                  [arm for arm in panel[label] if arm.startswith(group + "-")],
                                                  done, label, cause)
                    for group in ("union", "remedy")
                }
                write(OUT / "PAIRS.json", scores)
                print(label, [(g, r["complete"], r["c1_correct"]) for g, r in scores[label].items()], flush=True)

    watch.supervise(first=slot(), second=slot())
    wrong = {group: sum(row[group]["wrong_pick"] for row in scores.values()) for group in ("union", "remedy")}
    opened_rescued = sum(scores[label]["remedy"]["passed"] for label in MISSES)
    new_rescued = sum(scores[label]["remedy"]["passed"] and not scores[label]["union"]["passed"]
                      for label in labels if label.startswith("dev-en"))
    completed = {label: all(row[group]["complete"] for group in ("union", "remedy"))
                 for label, row in scores.items()}
    complete = all(done for label, done in completed.items() if label != "dev-fi0")
    no_harm = (all(not row["union"]["passed"] or row["remedy"]["passed"] for row in scores.values())
               if complete else None)
    silent = (all(row["silent"] for row in scores[NULL].values()) if completed[NULL] else None)
    success = complete and (opened_rescued >= 2 or new_rescued >= 2) and not wrong["remedy"] and silent and no_harm
    checkpoint("STAGE2", status="PASS" if success else "FAIL" if complete else "TIME_LIMIT_PARTIAL",
               cause=cause, wrong_picks=wrong, opened_rescued=opened_rescued, new_en_rescued=new_rescued,
               no_harm=no_harm, shuffle_silent=silent, pairs=pin(OUT / "PAIRS.json"))


if __name__ == "__main__":
    setup()
    compare()
