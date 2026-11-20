"""Run, publish and grade the frozen 30-card puzzle re-solves."""
from pathlib import Path
import sys

import hy1497_run as launcher
import hy1497_watch as watch
from ag1502_common import pool_for, selected_record
from ag1502_select import choose, distance, first_choice
from hy1497_io import pin, read, verify, write
from hy1497_packets import replay
from hy3025_inputs import answer
from pin1503_select import agreed, enumerate_pool, grade, pin_grade
import pf1474_select as c1
from ps3025_common import (
    CAP, HYBRID, INPUTS, MINIMUM, ORDER, OUT, PLANTS, PYTHON, RULE, SHUFFLE, TEXTS, WORK,
    checkpoint, input_plan, output, publish, remaining, setup, stage, verify_inputs,
)

PILOT = ("en0", "fi1")
HOLD = ("fi0", "en1")
PIN_ENGINE = Path("scripts/pin1503_engine.py").resolve()


def correctness():
    stage("STAGE0", 10 * 60)
    records, assets = verify_inputs()
    inputs = input_plan()
    source = read(INPUTS)["cases"]
    control = WORK / "inputs" / "supplied_key.json"
    write(control, dict(packet=verify(source["pilot_en0"]["clause"])["path"],
                        root_file=verify(source["pilot_en0"]["root"])["path"],
                        answer_pin=source["pilot_en0"]["answer"], donor_pin=source["pilot_fi1"]["answer"]))
    jobs = [
        watch.Job("toy_checks", 120, lambda start: [
            PYTHON, "-B", "scripts/pin1503_toys.py", output("toy_checks"), start]),
        watch.Job("supplied_key", 180, lambda _: [
            PYTHON, "-B", "scripts/ps3025_checks.py", output("supplied_key"), control]),
    ]
    timings = {}
    for job in jobs:
        timings.update(launcher.batch([job]))
        assert timings[job.name]["watchdog"] is None
    toys = read(output("toy_checks"))
    full = read(output("supplied_key"))
    assert toys["status"] == full["status"] == "PASS" and len(toys["cases"]) == 18
    checkpoint("STAGE0", status="PASS", prior_receipts=records, assets=assets, cases=inputs,
               toy_checks=toys, supplied_key=full, supplied_input=pin(control), timing=timings,
               pool_order=["H59", "H14", "1501 lazy", "1501 eager", "pinned"],
               fallback_arms=["H59", "H14"], pin_groups=["1511 hybrids", "1501 archive"],
               budgets=dict(pinned_awake_seconds=CAP, pinned_texts=TEXTS),
               truth_removed_hamming_radius=20)


def load_pools(entries):
    return {tag: pool_for(entry["packet"], entry["pools"]) for tag, entry in entries.items()}


def pins_for(case, arms):
    groups = arms if len(arms) == 2 else (arms[0] + arms[1], arms[2] + arms[3])
    return agreed(case, groups, RULE)


def run_pins(view, case, arms, tag, entry, pins=None):
    if pins is None:
        pins = pins_for(case, arms)
    path = WORK / "inputs" / (view + ".pins.json")
    if path.is_file():
        assert read(path) == pins
    else:
        write(path, pins)
    return dict(pins=pin(path), packet=entry["packet"], root=entry["root"], tag=tag)


def dev_references(pools, tags):
    evaluator = read(INPUTS)["cases"]
    result = {}
    for tag in tags:
        case = pools[tag][0].case
        key = answer(evaluator[tag]["answer"])
        flat = replay(case.packet(), key)
        assert len(flat) == 1027 and c1.verify_key(case, key) == flat
        result[tag] = flat
    return result


def remove_truth(arms, reference):
    return tuple([row for row in rows if distance(row["flat"], reference) > 20] for rows in arms)


def pin_audit(pools, entries):
    # Fix and hash every original pin set before reading the dev references.
    fixed = {}
    for tag, (template, arms, _) in pools.items():
        fixed[tag] = run_pins(tag, template.case, arms, tag, entries[tag])
    checkpoint("PINS_FIXED", status="SEALED", cases=fixed)
    refs = dev_references(pools, PLANTS)
    rows = {}
    for tag, spec in fixed.items():
        template, arms, _ = pools[tag]
        pins = read(verify(spec["pins"])["path"])
        unknown = sum(x is None for line in template.case.crib for x in line)
        rows[tag] = dict(pins=len(pins), freed=unknown - len(pins), sources=list(map(len, arms)))
        if tag in refs:
            rows[tag].update(pin_grade(template.case, pins, refs[tag]))
    checkpoint("PIN_AUDIT", status="PASS", cases=rows, pin_seal=pin(OUT / "PINS_FIXED.json"))
    return fixed


def prepare_views(pools, entries, fixed, originals, removed):
    views, specs = {}, {}
    # The evaluator uses the reference only to filter original pools here.
    refs = dev_references(pools, removed)
    for tag in originals:
        template, arms, _ = pools[tag]
        specs[tag] = fixed[tag]
        views[tag] = template, arms
        if tag not in removed:
            continue
        control = tag + "_removed"
        filtered = remove_truth(arms, refs[tag])
        specs[control] = run_pins(control, template.case, filtered, tag, entries[tag])
        specs[control]["removed"] = [len(a) - len(b) for a, b in zip(arms, filtered, strict=True)]
        views[control] = template, filtered
    return views, specs


def resolve(phase, specs):
    jobs = []
    for view, entry in specs.items():
        tag = f"{phase.lower()}_{view}"
        pins = read(verify(entry["pins"])["path"])
        if not pins:
            continue
        paths = [Path(verify(entry[field])["path"]).resolve() for field in ("packet", "root", "pins")]
        jobs.append(watch.Job(tag, CAP, lambda started, name=tag, paths=paths: [
            PYTHON, "-B", PIN_ENGINE, *paths, output(name).resolve(), CAP, TEXTS, started]))
    timings = launcher.batch(jobs)
    receipts = {}
    for view, entry in specs.items():
        tag = f"{phase.lower()}_{view}"
        timing = timings.get(tag)
        dest = output(tag)
        if timing is None:
            receipts[view] = dict(entry, status="SKIPPED_NO_PINS", output=None, timing=None)
        else:
            raw = read(dest) if dest.is_file() else {}
            receipts[view] = dict(entry, status=raw.get("status", "BEFORE_SNAPSHOT"),
                                  output=pin(dest) if raw else None, timing=timing)
    return receipts


def seal_and_pick(phase, views, specs, publish_paths=()):
    checkpoint(phase + "_INPUTS", status="SEALED", cases=specs)
    solves = resolve(phase, specs)
    checkpoint(phase + "_POOLS", status="SEALED", cases=solves)
    decisions = {}
    for view, (template, arms) in views.items():
        more = enumerate_pool(template, solves[view])
        # 1503 keeps the fallback confined to the original two search arms.
        pick, rule = choose("shared", arms[:2], first_choice(template, (*arms, more)))
        folder = WORK / "outputs" / f"{phase.lower()}_{view}_pick"
        decisions[view] = selected_record(template, pick, rule, folder)
    checkpoint(phase + "_DECISIONS", status="SEALED", cases=decisions,
               pools=pin(OUT / f"{phase}_POOLS.json"))
    publish([*publish_paths, phase + "_START", phase + "_INPUTS", phase + "_POOLS", phase + "_DECISIONS"],
            f"Seal step 1514 {phase.lower()} puzzle pools and picks")
    return solves, decisions


def grade_views(views, solves, decisions, refs):
    rows = {}
    for view, (template, arms) in views.items():
        solve = solves[view]
        pins = read(verify(solve["pins"])["path"])
        more = enumerate_pool(template, solve)
        reference = refs.get(solve["tag"])
        row = grade(template, arms, more, decisions[view], pins, reference)
        pick = row["pick"]
        qualifies = bool(reference and pick and pick["correct"] >= MINIMUM
                         and pick["exact_messages"] == 9
                         and pick["residuals_certified"] == 1027 - pick["correct"])
        if reference and not qualifies:
            row["miss"] = "selection" if (row["best"] or 0) >= MINIMUM else "search"
        timing = solve["timing"]
        row.update(qualifies=qualifies, wrong_pick=bool(pick and not qualifies), status=solve["status"],
                   removed=solve.get("removed"), peak_rss_bytes=timing["peak_rss_bytes"] if timing else None,
                   evaluable=timing is None or (solve["output"] is not None and timing["watchdog"] != "memory"))
        rows[view] = row
    return rows


def pilot():
    stage("PILOT", 2 * CAP + 5 * 60)
    entries = read(OUT / "STAGE0.json")["cases"]
    pools = load_pools(entries)
    fixed = pin_audit(pools, entries)
    views, specs = prepare_views(pools, entries, fixed, PILOT, PILOT)
    provenance = ("START", "STAGE0_START", "STAGE0", "PINS_FIXED", "PIN_AUDIT")
    if (OUT / "STAGE0_PATH_RETRY.json").is_file():
        provenance += ("STAGE0_PATH_RETRY",)
    solves, decisions = seal_and_pick("PILOT", views, specs, provenance)
    rows = grade_views(views, solves, decisions, dev_references(pools, PILOT))
    count = sum(rows[tag]["qualifies"] for tag in PILOT)
    wrong = sum(rows[tag + "_removed"]["wrong_pick"] for tag in PILOT)
    complete = all(row["evaluable"] for row in rows.values())
    return checkpoint("STAGE1", status="PASS" if count and not wrong and complete else "STOP",
                      passes=count, wrong_truth_removed=wrong, complete=complete, cases=rows)


def develop():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    stage("DEV", CAP + 5 * 60)
    entries = read(OUT / "STAGE0.json")["cases"]
    pools = load_pools({tag: entries[tag] for tag in (*HOLD, SHUFFLE)})
    fixed = read(OUT / "PINS_FIXED.json")["cases"]
    removed = HOLD if remaining() >= 2 * CAP + 5 * 60 else ()
    views, specs = prepare_views(pools, entries, fixed, (*HOLD, SHUFFLE), removed)
    solves, decisions = seal_and_pick("DEV", views, specs, ("STAGE1",))
    rows = read(OUT / "STAGE1.json")["cases"] | grade_views(
        views, solves, decisions, dev_references(pools, HOLD))
    passes = sum(rows[tag]["qualifies"] for tag in PLANTS)
    wrong = sum(row["wrong_pick"] for tag, row in rows.items() if tag.endswith("_removed"))
    shuffle = rows[SHUFFLE]
    silent = (not shuffle["pick"] and shuffle["readable"] == 0
              and all(arm["evaluable"] for arm in pools[SHUFFLE][2].values()))
    complete = bool(removed and all(row["evaluable"] for row in rows.values()))
    keep = all(rows[tag]["qualifies"] for tag in HOLD)
    result = "PASS" if passes >= 3 and keep and not wrong and silent and complete else (
        "FAIL" if complete else "INCOMPLETE")
    return checkpoint("STAGE2", status=result, passes=passes, retained=keep, shuffle_silent=silent,
                      wrong_truth_removed=wrong, truth_removed_not_run=sorted(set(HOLD) - set(removed)), cases=rows)


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    try:
        {"correctness": correctness, "pilot": pilot, "dev": develop}[action]()
    except Exception as error:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise
