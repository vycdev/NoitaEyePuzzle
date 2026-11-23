"""Develop the joint selector and freed-pin portfolio on graded 780-letter puzzles."""

import sys

from nj1606_common import replay

from je1707_endings import JOINT_METHOD, build, tiny
from je1707_preflight import at
from je1707_runtime import OLD, OUT, RUNS, boundary, checkpoint, copy, pin, read, setup
from je1707_search import portfolio, selected
from je1707_stock import EXHAUSTED, open_grade, qualifies


def stage1(method=JOINT_METHOD):
    preflight = read(OUT / "STAGE0.json")
    assert preflight["status"] == "PASS"
    end = boundary("STAGE1")
    build_timings = build(end)
    audit = tiny(end, method)
    previous = read(OLD / "OPENED780.json")["cases"]
    dev = read(at(preflight["prepared"]))["dev"]
    record = {}
    for label in ("fi1", "en1", "fi0"):
        tag = f"37-dev-{label}-780"
        spec = dev[tag]
        run = RUNS / tag
        if label == "fi1":
            before = preflight["reproductions"][tag]["fallback"]
        else:
            before = previous[f"37-opened-{label}-780"]["attempts"]["P8F"]
        raw_path = run / "joint-dev-first-replay.json"
        copy(at(before["snapshot"]), raw_path, before["snapshot"])
        raw, packet = read(raw_path), at(spec["packet"])
        replay(read(packet), raw["certificate"]["witness"], "L1249")
        decision = dict(status="REPLAY", snapshot=pin(raw_path), route=before["route"]) | selected(
            packet, raw_path, label[:2], run, end, "dev", method)
        truth = read(at(spec["answer"]))
        grade = open_grade(decision, packet, truth)
        original = preflight["reproductions"][tag]["grade"] if label == "fi1" else before["grade"]
        record[tag] = dict(decision=decision, grade=grade, stock_correct=original["correct"])
        checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=record)
    passed = qualifies(record["37-dev-fi1-780"]["grade"]) and all(
        record[f"37-dev-{label}-780"]["grade"]["correct"] >= record[f"37-dev-{label}-780"]["stock_correct"]
        for label in ("en1", "fi0")
    )
    checkpoint("STAGE1", status="PASS" if passed else "DID_NOT_PASS", method=method, cases=record,
               tiny=audit, build=build_timings)


def stage2():
    preflight = read(OUT / "STAGE0.json")
    assert preflight["status"] == "PASS"
    assert read(OUT / "STAGE1.json")["status"] in {"PASS", "DID_NOT_PASS"}
    end = boundary("STAGE2")
    tag = "37-dev-en0-780"
    spec = read(at(preflight["prepared"]))["dev"]
    old = preflight["reproductions"][tag]["fallback"]
    stock = read(RUNS / tag / "P8.json")
    base = dict(route="P8", status=preflight["reproductions"][tag]["stock"],
                snapshot=pin(RUNS / tag / "P8.json"), pins=stock["pins"])
    earlier = [base, *(dict(row, route=f"P8F-{row['rerun']:02d}") for row in old["reruns"])]
    rows = {}
    for case in (tag, tag + "-shuffle"):
        run = RUNS / case
        run.mkdir(exist_ok=True)
        packet, root = [at(spec[case][field]) for field in ("packet", "root")]
        rows[case] = portfolio(packet, root, at(spec[tag]["proposal"]), run, "en", end,
                               earlier=earlier if case == tag else None)
        checkpoint("STAGE2_PROGRESS", status="DECISIONS_BEFORE_GRADES", cases=rows)
    sealed = checkpoint("STAGE2_DECISIONS", status="BEFORE_PLANTED_RANKS",
                        cases={case: dict(status=decision["status"], route=decision["route"],
                                          attempts=[{field: attempt[field] for field in
                                                     ("route", "status", "snapshot") if field in attempt}
                                                    for attempt in decision["attempts"]])
                               for case, decision in rows.items()})
    packet = at(spec[tag]["packet"])
    truth = read(at(spec[tag]["answer"]))
    grade = open_grade(rows[tag], packet, truth)
    prior_ranks = read(OLD / "OPENED780.json")["cases"]["37-opened-en0-780"]["proposal"]["planted"]
    passed = qualifies(grade) and rows[tag + "-shuffle"]["status"] in EXHAUSTED
    checkpoint("STAGE2", status="PASS" if passed else "DID_NOT_PASS", cases=rows, grade=grade,
               planted_pin_ranks=prior_ranks["pin_ranks"], ranks_source=pin(OLD / "OPENED780.json"),
               decisions_before_ranks=pin(sealed))


if __name__ == "__main__":
    action = sys.argv[1]
    setup()
    try:
        {"stage1": stage1, "stage1-witness": lambda: stage1("witness"), "stage2": stage2}[action]()
    except Exception as exc:
        checkpoint(action.upper() + "_FAILURE", status="STOPPED", error=repr(exc))
        raise
