"""Run the zero-tolerance 43-card check and graded 37-card regressions."""

from nj1606_common import replay
from nj1606_prepare import cuts_for

from mp1711_endings import build as build_endings
from mp1711_packets import build_pair
from mp1711_preflight import CASE_NAMES, WORK1696, known
from mp1711_proposal import build, choose, compare43
from mp1711_runtime import (
    OUT, RUNS, at, awake, boundary, checkpoint, pin, read, setup, verify, write,
)
from mp1711_search import portfolio
from mp1711_stock import EXHAUSTED, open_grade, planted_ranks, qualifies


def cpu_seconds(record):
    """Add unique child timings within one case, including its proposal and scan."""
    timings = {}

    def visit(value):
        if isinstance(value, dict):
            if {"cpu_seconds", "pid", "launched_utc"} <= value.keys():
                timings[value["pid"], value["launched_utc"]] = value["cpu_seconds"]
            else:
                for child in value.values():
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(record)
    return round(sum(timings.values()), 3)


def prepare(case, tag, end):
    if "packet" in case:
        return case
    old = read(at(case["recrop_from"]["packet"]))
    answer = read(at(case["answer"]))
    rows, _ = build_pair(dict(old, crib=answer["plaintext"]), answer, f"mp1711_{tag}",
                         cuts_for(780), case["language"], None, end, matched=False)
    actual = rows[f"mp1711_{tag}"]
    for field in ("packet", "root"):
        verify(case["expected"][field], at(actual[field]))
    replay(read(at(actual["packet"])), answer, "L1249")
    return actual | dict(answer=case["answer"])


def solve_case(packet, root, directory, language, end, stock=None):
    choice = choose(packet, root, directory, end, stock)
    if choice["method"] is None:
        return dict(proposal=choice, decision=dict(status=choice["status"], route=None))
    if end - awake() < 3:
        return dict(proposal=choice, decision=dict(status="NOT_RUN_HARD_LIMIT", route=None))
    guess = at(choice["proposal"]["proposal"])
    decision = portfolio(packet, root, guess, directory, language, end)
    return dict(proposal=choice, decision=decision)


def grade_case(case, row, directory, end):
    packet = at(case["packet"])
    truth = read(at(case["answer"]))
    result = open_grade(row["decision"], packet, truth)
    answer = dict(grade=result)
    choice = row["proposal"]
    if choice["method"] is not None:
        guess = at(choice["proposal"]["proposal"])
        proposed = read(guess)
        wrong = [pin_row for pin_row in proposed["frequent"][:8] if proposed["T"][pin_row] != truth["T"][pin_row]]
        answer.update(wrong_pins=wrong, replay_count=choice["proposal"]["prefix_hits"])
        if end - awake() > 3:
            ranks = planted_ranks(packet, directory, truth, guess, end)
            assert wrong == [pin_row for pin_row in proposed["frequent"][:8] if ranks["pin_ranks"][pin_row] != 1]
            answer["planted_ranks"] = ranks
        if result is not None:
            from mp1711_stock import verify_path

            decision = row["decision"]
            ending = decision["ending"]
            if ending.get("status") == "COMPLETE":
                witness = read(verify_path(ending, "snapshot"))["witness"]
            else:
                witness = read(verify_path(decision, "snapshot"))["certificate"]["witness"]
            location = directory / "mp1711_selected_replay.json"
            write(location, witness)
            answer["selected_replay"] = pin(location)
    return answer


def complete_preflight(stage0, prepared, end):
    receipts = {}
    for tag, baseline in stage0["cases"].items():
        initial = baseline["decision"]
        if initial["status"] in EXHAUSTED:
            continue
        # The 15-minute checkpoint keeps any timed attempt. Resume only its
        # unproved tail under the same route and nominal per-arm cap.
        assert initial["status"] == "NOT_RUN_HARD_LIMIT"
        finished = []
        for attempt in initial["attempts"]:
            if attempt["status"] not in EXHAUSTED:
                break
            finished.append(attempt)
        case = prepared[tag]
        packet, root = (at(case[k]) for k in ("packet", "root"))
        path = at(baseline["proposal"]["proposal"])
        receipts[tag] = portfolio(packet, root, path, path.parent, case["language"], end, resumed=finished)
        assert receipts[tag]["status"] == "RESTRICTED_EXHAUSTED", receipts[tag]["status"]
    if receipts:
        checkpoint("mp1711_preflight_resume", status="PASS", cases=receipts)


def stage1():
    stage0 = read(OUT / "mp1711_stage0.json")
    assert stage0["status"] in {"PASS", "INCOMPLETE"}
    assert all(row["status"] == "PASS" for row in stage0["known"].values())
    end = boundary("mp1711_stage1", awake() + 6200)
    prepared = read(OUT / "mp1711_stage0_prepared.json")["cases"]
    complete_preflight(stage0, prepared, end)
    checked = build(end)
    directory = RUNS / "mp1711_reference43"
    directory.mkdir(exist_ok=True)
    reference = compare43(directory, end)
    checkpoint("mp1711_43check", status="PASS", **reference, assets=checked)
    ending_timings = build_endings(end)
    if "old-en0" in prepared:
        control = known(prepared["old-en0"], "old-en0", end)
        original = WORK1696 / "archive/37-en0-960.packet.json"
        physical960 = replay(read(original), read(at(prepared["old-en0"]["answer"])), "L1249")
        checkpoint("mp1711_old_case", status="PASS", known=control,
                   original960=pin(original), physical960=physical960, active_supplied=899)
    rows = {}
    for tag in CASE_NAMES:
        if tag not in prepared:
            rows[tag] = dict(status="UNAVAILABLE")
            continue
        if end - awake() < 10:
            rows[tag] = dict(status="NOT_RUN_HARD_LIMIT")
            continue
        print("Stage 1 case", tag, flush=True)
        case = prepare(prepared[tag], tag, end)
        directory = RUNS / f"mp1711_stage1-{tag}"
        preflight = stage0["cases"].get(tag, {}).get("proposal")
        historical = ({k: preflight[k] for k in ("proposal", "prefix_hits")}
                      | dict(source="stage 0") if preflight else None)
        row = solve_case(at(case["packet"]), at(case["root"]), directory, case["language"], end, historical)
        answer = grade_case(case, row, directory, end)
        rows[tag] = dict(**row, **answer, cpu_seconds=cpu_seconds(row | answer))
        checkpoint("mp1711_stage1_progress", status="RUNNING", cases=rows)
    rescued = sum(qualifies(rows[case].get("grade")) for case in CASE_NAMES[:3])
    opened = sum(qualifies(rows[case].get("grade")) for case in CASE_NAMES[3:])
    passed = rescued >= 2 and opened == 4
    checkpoint("mp1711_stage1", status="PASS" if passed else "DID_NOT_PASS",
               rescued=rescued, opened=opened, cases=rows, ending_builds=ending_timings,
               cpu_seconds=cpu_seconds(dict(rows=rows, reference=reference, builds=[checked, ending_timings])))


if __name__ == "__main__":
    setup()
    try:
        stage1()
    except Exception as exc:
        checkpoint("mp1711_stage1_error", status="ERROR", error=repr(exc))
        raise
