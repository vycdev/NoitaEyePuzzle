"""Replay every saved repair and apply the unchanged C1 on the sealed unions."""
from collections import Counter
import sys

from cf1453_data import check, verified
from cf1453_evaluate import passed
from cn1420_stages import load_numpy
from er1459_inputs import CF, DEVELOPMENT, OPENED, PF, path
from er1459_panel import CONTROLS, LABELS, group, output, verify_frozen
from er1459_watch import OUT, WORK, checkpoint, ensure_time, setup
from pf1451_pool import decide, physical_truth
from sc1409_replay_io import parse, pin, read, write


def accuracy(candidate, truth):
    return sum(x == y for left, right in zip(candidate, truth, strict=True)
               for x, y in zip(left, right, strict=True))


def failure(run, selection, ceiling):
    if passed(selection):
        return None
    if selection["equivalent_at_98"]:
        return "selection"
    if run["status"] == "NO_LEADER":
        return "search produced no legal leader"
    if run["status"] == "DROPPED_FOR_AWAKE_LIMIT":
        return "awake limit"
    if ceiling is not None and ceiling < 1007:
        return "target rule left too many errors frozen in the exterior"
    if any(a["watchdog"] == "memory" for a in run["attempts"]):
        return "whole repair size"
    return "repair search fell short within the selected release"


def case_grade(label):
    case = parse(path(label, "txt"))
    pools = list(read(path(label, "union.json")).items())
    answer = WORK / "answers" / f"{label}.json"
    truth = read(answer) if answer.exists() else None
    reference = physical_truth(case, truth)
    runs = read(OUT / "STAGE3.json")["runs"]
    run = runs[label]
    repairs = []
    for attempt in run["attempts"]:
        if attempt["output"]:
            saved = read(verified(attempt["output"]))["candidates"]
            check(len(saved) == attempt["candidates"], f"{label}: sealed candidate count differs")
            repairs.extend(saved)
    selection = decide(case, truth, pools + ([("endpoint repair", repairs)] if repairs else []))
    # The baseline is the exact previously replayed union. The ordered inputs
    # were frozen and the combined selector replays every old and new witness.
    tag = label.split("_", 1)[1]
    if label in DEVELOPMENT:
        prior = read(PF / "STAGE2.json")["cases"][tag]
    elif label in OPENED:
        prior = read(CF / "STAGE4_FI0_UNION.json")["cases"][tag]["union"]
    else:
        prior = None
    no_new_text = None
    if prior is not None:
        actual_counts = {name: len(rows) for name, rows in pools}
        check(actual_counts == {name: stats["records"] for name, stats in prior["records_by_source"].items()},
              f"{label}: prior pool counts differ")
        old_digests = {row["text_sha256"] for _, rows in pools for row in rows}
        no_new_text = all(row["text_sha256"] in old_digests for row in repairs)
        if no_new_text:
            assert selection["top_digests"] == prior["top_digests"]
            old, new = prior["c1"], selection["c1"]
            assert (None if old is None else old["text_sha256"]) == (None if new is None else new["text_sha256"])
    correct_histogram = Counter()
    if reference is not None:
        for row in repairs:
            correct_histogram[accuracy(row["witness"]["plaintext"], truth["plaintext"])] += 1
    starts = []
    if reference is not None and run["attempts"]:
        leader = read(path(label, "leader.json"))["witness"]["plaintext"]
        residuals = {m+1: [i+1 for i, (x, y) in enumerate(zip(body, planted, strict=True)) if x != y]
                     for m, (body, planted) in enumerate(zip(leader, truth["plaintext"], strict=True))}
        for attempt in run["attempts"]:
            if "start" in attempt:
                message, start = attempt["message"], attempt["start"]
                wrong_outside = sum(len(v) if m != message else sum(i <= start for i in v)
                                    for m, v in residuals.items())
                starts.append(dict(message=message, start=start, exterior_accuracy_ceiling=1027-wrong_outside))
    else:
        residuals = None
    ceiling = max((r["exterior_accuracy_ceiling"] for r in starts), default=None)
    baseline_pass = passed(prior) if prior is not None else None
    result = dict(c1=selection["c1"], checks=selection["checks"], best_correct=selection["best_correct"],
                  repairs=len(repairs), repair_distinct=len({r["text_sha256"] for r in repairs}),
                  best_repair=max(correct_histogram, default=None),
                  repair_histogram=dict(sorted(correct_histogram.items())),
                  baseline=None if prior is None else prior["c1"], baseline_pass=baseline_pass,
                  pass_98=reference is not None and passed(selection),
                  new_text=(None if no_new_text is None else not no_new_text),
                  passing_to_abstention=bool(baseline_pass and selection["c1"] is None),
                  wrong_return=bool(reference is not None and selection["c1"] and not passed(selection)),
                  failing_link=None if reference is None else failure(run, selection, ceiling),
                  leader_residuals=residuals, released_spans=starts,
                  total_messages_rechecked=sum(r["exact_message_checks"] for r in selection["records_by_source"].values()),
                  unique_replayed=selection["unique_replayed"], top_digests=selection["top_digests"])
    write(output(f"grade_{label}"), result)


def grade():
    ensure_time("grade")
    verify_frozen()
    seal = pin(OUT / "STAGE3.json")
    checkpoint("GRADE_START", status="RUNNING", sealed=seal)
    timings = group([(f"grade_{label}", 300, ["scripts/er1459_grade.py", "one", label]) for label in LABELS])
    assert all(t["returncode"] == 0 for t in timings.values())
    result = {tag: read(output(f"grade_{tag}")) for tag in LABELS}
    opened = sum(result[tag]["pass_98"] for tag in OPENED)
    dev = sum(result[tag]["pass_98"] for tag in DEVELOPMENT)
    runs = read(OUT / "STAGE3.json")["runs"]
    observed = [tag for tag in CONTROLS if runs[tag]["status"] != "DROPPED_FOR_AWAKE_LIMIT"]
    clean = all(result[tag]["c1"] is None for tag in observed)
    wrong = [tag for tag in LABELS if result[tag]["wrong_return"]]
    passing_lost = [tag for tag in LABELS if result[tag]["passing_to_abstention"]]
    eligible = opened >= 3 and dev == 4 and clean and len(observed) >= 3 and not wrong
    checkpoint("GRADE", status="HANDOFF_ELIGIBLE" if eligible else "BELOW_HANDOFF",
               sealed=seal, opened_pass=opened, dev_pass=dev, controls_clean=clean,
               controls_completed=observed, wrong_returns=wrong, passes_turned_to_abstention=passing_lost,
               cases=result, timings=timings)


if __name__ == "__main__":
    if sys.argv[1] == "one":
        load_numpy()
        case_grade(sys.argv[2])
    else:
        setup()
        grade()
