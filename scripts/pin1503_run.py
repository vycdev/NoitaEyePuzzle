"""Calibrate, freeze, run, and grade the pinned synthetic puzzle panels."""
from pathlib import Path
import sys

from ag1502_archive import EAGER, FRESH, KNOWN, extra_shuffles, three_eighths, two_fifths
from ag1502_common import DEV, LANE2, MINIMUM, NULL, pool_for, relocate, replay
from hy1497_run import batch, publish
from hy1497_watch import Job, PYTHON
import pf1474_select as c1
from pin1503_common import (
    AG, ENTRY_MIN, OUT, PIN_CAP, PIN_TEXT_CAP, SELECTOR_REVISION, WORK, checkpoint,
    frozen_dependencies, output, pin, read, setup, stage, verify, verify_freeze, write,
)
from pin1503_select import RULES, TAIL, agreed, decide, enumerate_pool, grade, pin_grade

PILOT = "1493/opened_fi1"


def pin_solve(category, specs, solver_dir=None):
    jobs, entries = [], {}
    solver_root = solver_dir or Path.cwd()
    engine = (solver_root / "scripts" / "pin1503_engine.py").resolve()
    inputs = (solver_dir or WORK) / "inputs"
    for label, (packet, root, pins) in specs.items():
        tag = f"{category}_{label}".replace("/", "_")
        path = inputs / (tag + ".pins.json")
        write(path, pins)
        if not pins:
            entries[label] = dict(status="SKIPPED_NO_PINS", pins=pin(path), output=None)
            continue
        dest = output(tag)
        packet, root = verify(packet)["path"], verify(root)["path"]
        entries[label] = dict(pins=pin(path), packet=pin(packet), root=pin(root))
        command_paths = [Path(p).resolve() for p in (packet, root, path, dest)]
        jobs.append(Job(tag, PIN_CAP, lambda start, paths=command_paths:
                        [PYTHON, "-B", engine, *paths, PIN_CAP, PIN_TEXT_CAP, start], cwd=solver_dir))
    timings = batch(jobs)
    for label, entry in entries.items():
        if "status" in entry:
            continue
        tag = f"{category}_{label}".replace("/", "_")
        dest = output(tag)
        timing = timings[tag]
        raw = read(dest) if dest.is_file() else {}
        status = raw.get("status", "BEFORE_SNAPSHOT")
        entry.update(status=status, output=pin(dest) if raw else None, timing=timing,
                     completed=status in ("EXHAUSTED", "UNSAT", "UNSAT_ROOT")
                     and timing["watchdog"] is None)
    return entries


def archive_pairs():
    local = read(EAGER / "CONTROL_INPUTS.json")["cases"]
    known = read(KNOWN / "CONTROL_INPUTS.json")["cases"]
    fresh = read(FRESH / "FRESH_ROOTS.json")["cases"]
    for label, packet, arms, answer, source, answer_pin in (*two_fifths(), *three_eighths()):
        step, tag = label.split("/")
        if step == "1493":
            root = relocate(known[tag]["root"], LANE2)
        elif step == "1498":
            root = relocate(fresh[tag]["root"], LANE2)
        else:
            root = verify(local[tag]["root"])
        template, pair, stats = pool_for(packet, arms)
        reference = replay(template.case.packet(), answer) if answer else None
        if answer:
            assert reference == c1.verify_key(template.case, answer)
        yield label, template, pair, reference, packet, root, dict(
            source=pin(source), answer=answer_pin, pools={name: row["output"] for name, row in arms.items()},
            roots=root, packet=packet, counts=list(map(len, pair)), stats=stats)


def calibrate():
    stage("STAGE0_START", 1800)
    frozen_dependencies()
    job = Job("toys", 120, lambda start: [PYTHON, "-B", "scripts/pin1503_toys.py", output("toys"), start])
    timing = batch([job])["toys"]
    assert timing["watchdog"] is None
    checkpoint("TOYS", **read(output("toys")), timing=timing)
    pairs = list(archive_pairs())
    cases = {}
    for label, template, arms, reference, _, _, provenance in pairs:
        if reference is not None:
            cases[label] = dict(provenance, rules={
                rule: pin_grade(template.case, agreed(template.case, arms, rule), reference) for rule in RULES})
    totals = {}
    for rule in RULES:
        nonempty = [row["rules"][rule] for row in cases.values() if row["rules"][rule]["pins"]]
        total = sum(row["pins"] for row in nonempty)
        correct = sum(row["correct_pins"] for row in nonempty)
        totals[rule] = dict(paired_views=len(nonempty),
                            all_correct=sum(not row["wrong_positions"] for row in nonempty),
                            pins=total, correct_pins=correct, precision=correct / total)
    winner = max(RULES, key=lambda rule: (totals[rule]["all_correct"], RULES.index(rule)))
    checkpoint("CALIBRATION", status="SELECTED", rule=winner, totals=totals, cases=cases)
    label, template, arms, reference, packet, root, _ = next(row for row in pairs if row[0] == PILOT)
    assert decide(template, arms, [], WORK / "outputs" / "pilot_prior")["selected"] is None
    pins = agreed(template.case, arms, winner)
    pilot = pin_solve("pilot", {label: (packet, root, pins)})[label]
    more = enumerate_pool(template, pilot)
    pilot_pass = bool(pilot.get("completed") or more)
    checkpoint("PILOT", status="PASS" if pilot_pass else "FAIL", case=label, solver=pilot,
               grade=grade(template, arms, more, decide(template, arms, more, WORK / "outputs" / "pilot_pick"),
                           pins, reference))
    if not pilot_pass:
        return checkpoint("STAGE0", status="PILOT_STOP", rule=winner)
    return safety(pairs, winner)


def safety(pairs, winner):
    stage("ARCHIVE_SAFETY_START", 900)
    views = {}
    for label, template, arms, reference, packet, root, _ in pairs:
        if reference:
            arms = tuple([row for row in arm if MINIMUM > sum(
                x == y for x, y in zip(row["flat"], reference, strict=True))] for arm in arms)
        pins = agreed(template.case, arms, winner)
        views[label] = template, arms, reference, packet, root, pins
    solves = pin_solve("safety", {label: (packet, root, pins)
                                  for label, (_, _, _, packet, root, pins) in views.items()})
    rows = {}
    for label, (template, arms, reference, _, _, pins) in views.items():
        solved = solves[label]
        more = enumerate_pool(template, solved)
        picked = decide(template, arms, more, WORK / "outputs" / ("safety_pick_" + label.replace("/", "_")))
        result = grade(template, arms, more, picked, pins, reference)
        unsafe = bool(result["pick"] and (reference is None or result["pick"]["correct"] < MINIMUM))
        rows[label] = dict(result, shuffle=reference is None, unsafe=unsafe, solver=solved)
    for label, entry in extra_shuffles().items():
        rows[label] = dict(shuffle=True, unsafe=False, original_counts=entry["certificate_counts"],
                           ressolve_texts=0, pick=None, readable=0,
                           solver=dict(status="SKIPPED_EMPTY_ARCHIVE"), source=entry["source"])
    wrong = sum(row["unsafe"] for row in rows.values() if not row["shuffle"])
    shuffle = sum(row["unsafe"] or row["readable"] > 0 for row in rows.values() if row["shuffle"])
    incomplete_evidence = sum(row["solver"].get("timing", {}).get("watchdog") == "memory"
                              or row["solver"]["status"] == "BEFORE_SNAPSHOT" for row in rows.values())
    return checkpoint("STAGE0", status="PASS" if not (wrong or shuffle or incomplete_evidence) else "SAFETY_STOP",
                      rule=winner, unsafe_truth_removed=wrong, unsafe_shuffles=shuffle,
                      unevaluable_views=incomplete_evidence, cases=rows)


def freeze():
    calibration = read(OUT / "STAGE0.json")
    if calibration["status"] != "PASS":
        return calibration
    stage("FREEZE_START", 120)
    old = frozen_dependencies()
    paths = [p for p in OUT.iterdir() if p.is_file()]
    scripts = sorted(Path("scripts").glob("pin1503_*.py"))
    added = [AG / name for name in ("FREEZE.json", "DEV_INPUTS.json", "AG1502DEV_SEAL.json")]
    checkpoint("FREEZE", status="FROZEN", rule=calibration["rule"], extra_selector=None, tail=TAIL,
               selector_revision=SELECTOR_REVISION, engine_revision=old["engine_revision"],
               pinned_engine_patch=pin(OUT / "PIN_ENGINE.patch"),
               engine=old["engine"], assets=old["assets"], scripts=[pin(p) for p in scripts],
               protocol_inputs=[pin(p) for p in (*paths, *added)],
               pin_cap=PIN_CAP, pin_text_cap=PIN_TEXT_CAP, entry_handoff_seconds=ENTRY_MIN,
               prefixes=old["prefixes"], known=old["known"], minimum=MINIMUM,
               law="L1249", cards=29, readers="floor", budget_seconds=1200, text_cap=400)
    publish([*paths, *scripts, OUT / "FREEZE.json"], "Freeze the pinned three-eighths Noita puzzle re-solve")


def select_panel(entries, pairs, rule, category, solver_dir=None):
    views, specs = {}, {}
    for label, entry in entries.items():
        template, arms, stats = pool_for(entry["clause"], pairs[label])
        pins = agreed(template.case, arms, rule)
        views[label] = template, arms, stats, pins
        specs[label] = entry["clause"], entry["root"], pins
    solves = pin_solve(category, specs, solver_dir)
    decisions = {}
    for label, (template, arms, _, _) in views.items():
        more = enumerate_pool(template, solves[label])
        decisions[label] = decide(template, arms, more, WORK / "outputs" / (category + "_pick_" + label))
    checkpoint(category.upper() + "_PICKS", status="SEALED", resolves=solves, cases=decisions)
    return views, solves, decisions


def grade_panel(views, solves, decisions, answers, null, name):
    results = {}
    for label, (template, arms, stats, pins) in views.items():
        solved = solves[label]
        more = enumerate_pool(template, solved)
        reference = replay(template.case.packet(), answers[label]) if label != null else None
        if reference:
            assert reference == c1.verify_key(template.case, answers[label])
        case = grade(template, arms, more, decisions[label], pins, reference)
        passed = bool(reference and case["pick"] and case["pick"]["correct"] >= MINIMUM)
        silent = (case["pick"] is None and case["readable"] == 0
                  and all(arm["evaluable"] for arm in stats.values())) if label == null else None
        diagnosis = None
        if reference and not passed:
            diagnosis = dict(wrong_pin_excluded_exact_truth=bool(case["wrong_positions"]),
                             cap=solved["status"] in ("TEXT_LIMIT", "CAPPED", "BEFORE_SNAPSHOT"),
                             selector_refused_available_98=bool((case["best"] or 0) >= MINIMUM and not case["pick"]),
                             selector_picked_below_98=bool(case["pick"]))
        results[label] = dict(case, passed=passed, null_silent=silent, solvers=stats,
                              pin_status=solved["status"], completed=solved.get("completed"),
                              timing=solved.get("timing"), miss=diagnosis)
    passes = sum(case["passed"] for case in results.values())
    silent = results[null]["null_silent"]
    limits = all(not case["timing"] or case["timing"]["watchdog"] != "memory" for case in results.values())
    return checkpoint(name, status="PASS" if passes >= 3 and silent and limits else "FAIL",
                      passed=passes, null_silent=silent, memory_limits=limits, cases=results)


def develop():
    rule = verify_freeze()["rule"]
    stage("STAGE1_START", 2 * PIN_CAP + 120)
    entries = read(AG / "DEV_INPUTS.json")
    seals = read(AG / "AG1502DEV_SEAL.json")["cases"]
    pairs = {label: dict(H59=entry["H59"], H14=entry.get("H14") or seals[label])
             for label, entry in entries.items()}
    views, solves, decisions = select_panel(entries, pairs, rule, "dev")
    answers = {label: read(verify(entries[label]["answer"])["path"]) for label in DEV}
    return grade_panel(views, solves, decisions, answers, NULL, "STAGE1")


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    try:
        {"calibrate": calibrate, "freeze": freeze, "dev": develop}[action]()
    except Exception as error:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
