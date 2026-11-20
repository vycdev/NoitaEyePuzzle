"""Freeze, run and grade the two frozen hybrid arms on the 1497 practice panel."""
from pathlib import Path
import sys

from ag1502_archive import calibrate
from ag1502_common import (
    CAP, DEV, ENGINE_REVISION, HYBRID, MINIMUM, NULL, OUT, PREFIXES, TEXT_CAP, WORK, checkpoint,
    correct, frozen_engine, grade, pin, pool_for, publish, read, replay, selected_record,
    setup, stage, verify, verify_freeze, write,
)
from ag1502_select import CANDIDATES, choose, first_choice
from hy1497_run import search_set


def old_panel():
    entries = read(HYBRID / "INPUTS.json")["cases"]
    h59 = read(HYBRID / "PANEL_SEAL.json")["cases"]
    h14 = read(HYBRID / "PILOT_SEAL.json")["cases"]["H14_dev_EN_a"]
    cases = {}
    for label in (*DEV, NULL):
        entry = entries[label]
        row = h59[label]
        assert row["arm"] == "H59" and row["timing"]["budget_seconds"] == CAP
        assert row["input"] == entry["clause"] and row["root"] == entry["root"]
        pins = {field: verify(entry[field]) for field in ("clause", "root", "answer") if field in entry}
        cases[label] = dict(pins, H59=row)
        verify(row["output"])
    assert h14["arm"] == "H14" and h14["timing"]["budget_seconds"] == CAP
    assert h14["input"] == cases[DEV[0]]["clause"] and h14["root"] == cases[DEV[0]]["root"]
    verify(h14["output"])
    cases[DEV[0]]["H14"] = h14
    return cases


def freeze():
    criterion_path = OUT / "STAGE0.json"
    if criterion_path.is_file():
        criterion = read(criterion_path)
    else:
        stage("STAGE0_START", 600)
        criterion = calibrate()
    engine, assets = frozen_engine()
    panel = old_panel()
    if not criterion["winner"]:
        return criterion
    panel_path = OUT / "DEV_INPUTS.json"
    write(panel_path, panel)
    sampler = Path("results/freshgate716c_1412_20261118/GENERATION_FREEZE.json")
    protocol_inputs = [pin(path) for path in (criterion_path, panel_path, OUT / "PROTOCOL.md", sampler)]
    protocol_inputs.extend(verify(item) for item in read(sampler)["source_model_pins"])
    protocol_inputs.extend(pin(path) for path in map(Path, (
        "scripts/fg1389_run.py", "scripts/lf1458_family.py", "scripts/pf1474_panel.py",
        "results/known25_1493_20261120/CONTROL_INPUTS.json", "scripts/lb1394_common.py",
        "scripts/hy1497_watch.py", "scripts/hy1497_run.py", "scripts/hy1497_grade.py",
        "scripts/hy1497_packets.py")))
    checkpoint("FREEZE", status="FROZEN", candidate=criterion["winner"], candidate_order=CANDIDATES,
               engine_revision=ENGINE_REVISION, engine_patch=None, engine=engine, assets=assets,
               scripts=[pin(path) for path in sorted(Path("scripts").glob("ag1502_*.py"))],
               protocol_inputs=protocol_inputs,
               budget_seconds=CAP, text_cap=TEXT_CAP, law="L1249", cards=29, readers="floor",
               prefixes=list(PREFIXES), known=sum(PREFIXES), minimum=MINIMUM, passes_required=3,
               synthetic_only=True, arms=["H59", "H14"], dev=list(DEV), shuffle=NULL)
    paths = [p for p in OUT.iterdir() if p.is_file()]
    publish([*sorted(paths), *sorted(Path("scripts").glob("ag1502_*.py"))],
            "Freeze cross-arm agreement for the Noita puzzle panels")


def replay1497():
    stage("REPLAY_1497_START", 240)
    frozen = verify_freeze()
    case_rows = {}
    recorded = read(HYBRID / "STAGE2.json")["cases"]
    pilot = read(HYBRID / "STAGE1.json")["cases"]["H14_dev_EN_a"]["full"]
    for label, entry in read(OUT / "DEV_INPUTS.json").items():
        seals = {arm: entry[arm] for arm in ("H59", "H14") if arm in entry}
        template, arms, stats = pool_for(entry["clause"], seals)
        answer = read(verify(entry["answer"])["path"]) if "answer" in entry else None
        reference = replay(template.case.packet(), answer) if answer else None
        replayed = {}
        for name, rows in zip(seals, arms, strict=True):
            old = recorded[label]["full"] if name == "H59" else pilot
            row, rule = first_choice(template, (rows,))
            best = max((correct(r, reference) for r in rows), default=None) if reference else None
            assert stats[name]["certificates"] == old["certificates"] and best == old["best_correct"], (label, name)
            assert rule == old["C1_rule"] and correct(row, reference) == (old["C1"] or {}).get("correct")
            assert (row or {}).get("text_sha256") == (old["C1"] or {}).get("text_sha256")
            replayed[name] = dict(certificates=len(rows), best_correct=best,
                                  C1=correct(row, reference), C1_rule=rule)
        pair = arms if len(arms) == 2 else (arms[0], [])
        row, rule = choose(frozen["candidate"], pair, first_choice(template, pair))
        case_rows[label] = dict(arms=replayed, selected=correct(row, reference), rule=rule,
                                both_available=len(arms) == 2)
    checkpoint("REPLAY_1497", status="REPORT_ONLY", cases=case_rows)


def decisions(entries, pairs, candidate, category):
    results = {}
    for label, entry in entries.items():
        template, arms, _ = pool_for(entry["clause"], pairs[label])
        pick, rule = choose(candidate, arms, first_choice(template, arms))
        results[label] = selected_record(template, pick, rule, WORK / "outputs" / f"{category}_{label}_pick")
    return checkpoint(f"{category.upper()}_DECISIONS", status="SEALED", cases=results)["cases"]


def grade_panel(entries, pairs, chosen, answers, null, receipt):
    grades = {}
    for label, entry in entries.items():
        template, arms, stats = pool_for(entry["clause"], pairs[label])
        grades[label] = grade(template, arms, stats, chosen[label], answers.get(label))
    passes = sum(row["passed"] for row in grades.values())
    silent = grades[null]["null_silent"]
    legal = all(not row["selected"] or row["selected"]["exact_messages"] == 9 for row in grades.values())
    peak = max(arm["peak_rss_bytes"] for row in grades.values() for arm in row["arms"].values())
    return checkpoint(receipt, status="PASS" if passes >= 3 and silent and legal else "FAIL",
                      passes=passes, null_silent=silent, all_returns_exact=legal,
                      peak_rss_bytes=peak, cases=grades)


def develop():
    frozen = verify_freeze()
    entries = read(OUT / "DEV_INPUTS.json")
    stage("STAGE1_START", 2 * CAP + 360)
    jobs = [(label, label, "H14", CAP) for label in (*DEV[1:], NULL)]
    seals = search_set("ag1502dev", entries, jobs)
    pairs = {label: dict(H59=entry["H59"], H14=entry.get("H14") or seals[label])
             for label, entry in entries.items()}
    chosen = decisions(entries, pairs, frozen["candidate"], "dev")
    answers = {label: read(verify(entries[label]["answer"])["path"]) for label in DEV}
    return grade_panel(entries, pairs, chosen, answers, NULL, "STAGE1")


if __name__ == "__main__":
    setup()
    action, = sys.argv[1:]
    try:
        {"freeze": freeze, "replay1497": replay1497, "dev": develop}[action]()
    except Exception as error:
        checkpoint(f"{action.upper()}_ERROR", status="ERROR", error=repr(error))
        raise
