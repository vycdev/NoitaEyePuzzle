"""Freeze the answer-free ranking, then run the archived development panel."""

import sys

from b83_1757_baseline import BASELINE_WORKER, K, baseline, install_baseline
from b83_1757_common import (
    LIBRARY, MISSES, OUT, READ_CPU, REGRESSIONS, RESERVE, SCRIPT, SHUFFLES,
    begin, checkpoint, grade, left, packet_case, path, pin, publish, read, setup,
)
from b83_1757_run import attempt
from ft1578_runtime import interruptible
from se1731_panel import confirm_pushed

PILOT_ORDER = (*MISSES, *SHUFFLES)
DEVELOP_ORDER = (*MISSES[:2], *REGRESSIONS, *SHUFFLES, MISSES[-1])


def pilot():
    stage1 = OUT / "STAGE1.json"
    assert read(stage1)["status"] == "PASS"
    confirm_pushed(stage1)
    begin(2, order=PILOT_ORDER, budget_cpu_seconds=READ_CPU)
    rule_path = OUT / "BLAME_RULE.json"
    if not rule_path.exists():
        checkpoint(rule_path.stem, status="FROZEN_BEFORE_BLAME_GRADING", k=K, budget_cpu_seconds=READ_CPU,
                   score="Measure exact contiguous replay for the actual reader proposals and the same "
                   "proposals with single-letter menu rows promoted by physical replay. Keep the longest "
                   "trace, breaking ties in original, v2, original-promoted, v2-promoted order. "
                   "For each message, perturb one move use on "
                   "the failed glyph's path since its last observation. An allowed destination must "
                   "reach the failed reader through the unchanged intervening action sequence. Take the "
                   "greatest preserved-prefix extension, capped at 12 reads per message and letter. "
                   "Discount contributions by inverse square root of distance and multiply by 0.25 for "
                   "supplied actions. Add 0.05 times the best relaxed reachability weight and divide "
                   "by the square root of one plus the letter's supplied transition count. Break ties "
                   "by frozen reader core counts, hidden replay occurrences and ascending letter number. "
                   "Fixed rows go last and are ineligible.",
                   baseline_phase_caps=[["repair", 360], ["v2", 60], ["repair_v2", 360], ["engine", 1500]],
                   development_order=DEVELOP_ORDER, v4w=read(OUT / "STAGE0.json")["v4w"],
                   scripts=[pin(p) for p in sorted(SCRIPT.glob("b83_1757_*")) if p.stem not in {"b83_1757_close", "b83_1757_fresh"}],
                   replay_scorer=pin(LIBRARY))
        ordinary = [SCRIPT / "b83_1757_baseline.py", SCRIPT / "b83_1757_develop.py"]
        publish("Freeze the answer-free move blame ranking",
                [OUT / "STAGE2_START.json", rule_path, SCRIPT / "b83_1757_run.py", *ordinary])
    frozen = install_baseline()
    outcomes, partial = {}, None
    for tag in PILOT_ORDER:
        decision = OUT / f"PILOT_{tag}.json"
        if decision.exists():
            outcomes[tag] = read(decision)
            continue
        if left() <= RESERVE:
            break
        result = baseline(frozen, tag)
        if result is None:
            partial = dict(case=tag, trials=read(BASELINE_WORKER / f"{tag}.phases.json"),
                           interrupted=read(BASELINE_WORKER / f"{tag}.stopped.json"))
            break
        outcomes[tag] = checkpoint(decision.stem, case=tag, **result)
    confirm_pushed(rule_path)
    # Only this post-freeze reporting code looks at the archived absent rows.
    true_ranks = {tag: {x: outcomes[tag]["blame"]["order"].index(x) + 1
                        for x in packet_case(tag)["absent"]}
                  for tag in MISSES if tag in outcomes}
    complete = len(outcomes) == len(PILOT_ORDER)
    checkpoint("STAGE2", status="COMPLETE" if complete else "AWAKE_LIMIT", rule=pin(rule_path),
               true_letter_ranks=true_ranks, fi1_letter12_rank=(outcomes["fi1"]["blame"]["order"].index(12) + 1
                                                              if "fi1" in outcomes else None),
               free={tag: row["blame"]["free"] for tag, row in outcomes.items()},
               cpu_seconds={tag: row["cpu_seconds"] for tag, row in outcomes.items()},
               decisions={tag: pin(OUT / f"PILOT_{tag}.json") for tag in outcomes},
               missing=[tag for tag in PILOT_ORDER if tag not in outcomes], partial=partial)
    publish("Record the 720-letter move blame pilot",
            [OUT / "STAGE2.json", *sorted(OUT.glob("PILOT_*.json"))])
    return complete


def develop():
    stage2 = read(OUT / "STAGE2.json")
    assert stage2["status"] == "COMPLETE"
    assert pin(OUT / "BLAME_RULE.json") == stage2["rule"]
    rule = read(path(stage2["rule"]))
    confirm_pushed(path(stage2["rule"]))
    assert all(path(spec).is_file() for spec in rule["scripts"])
    begin(3, order=DEVELOP_ORDER, rule=stage2["rule"], budget_cpu_seconds=READ_CPU)
    frozen = install_baseline()
    outcomes, shuffle_key = {}, None
    for tag in DEVELOP_ORDER:
        decision = OUT / f"DEV_{tag}.json"
        if decision.exists():
            outcomes[tag] = read(decision)
        elif left() <= RESERVE:
            break
        elif tag in REGRESSIONS:
            result = baseline(frozen, tag)
            if result is None:
                break
            if result["witness"] is not None:
                rated = grade(packet_case(tag), path(result["witness"]))
                compact = {field: value for field, value in rated.items() if field != "residuals"}
                outcomes[tag] = checkpoint(decision.stem, case=tag, free=[], grade=compact, **result)
            else:
                outcomes[tag] = checkpoint(decision.stem, **attempt(f"dev-{tag}", tag, result["blame"]["free"]))
        else:
            free = stage2["free"][tag]
            outcomes[tag] = checkpoint(decision.stem, **attempt(f"dev-{tag}", tag, free, full_cpu=tag in SHUFFLES))
        if tag in SHUFFLES and outcomes[tag].get("witness") is not None:
            shuffle_key = tag
            break
        if outcomes[tag]["status"] == "AWAKE_LIMIT":
            break
    positive = (*MISSES[:2], *REGRESSIONS)
    shuffle_keyless = {tag: row.get("witness") is None and (
        row["status"] == "RESTRICTED_UNSAT" or row.get("timing", {}).get("cpu_seconds", 0) >= 1499.95)
        for tag, row in outcomes.items() if tag in SHUFFLES}
    reads = {tag: outcomes.get(tag, {}).get("grade", {}).get("qualifies", False) for tag in positive}
    passed = shuffle_key is None and all(reads.values()) and all(shuffle_keyless.get(tag) for tag in SHUFFLES)
    missing = [tag for tag in DEVELOP_ORDER if tag not in outcomes]
    status = ("SHUFFLE_KEY" if shuffle_key else "PASS" if passed else
              "AWAKE_LIMIT" if missing or any(x["status"] == "AWAKE_LIMIT" for x in outcomes.values())
              else "DID_NOT_PASS")
    checkpoint("STAGE3", status=status, reads=reads, shuffles_keyless=shuffle_keyless,
               shuffle_with_key=shuffle_key, missing=missing,
               decisions={tag: pin(OUT / f"DEV_{tag}.json") for tag in outcomes}, rule=stage2["rule"])
    publish("Record the blamed-move development reruns",
            [OUT / "STAGE3_START.json", OUT / "STAGE3.json", *sorted(OUT.glob("DEV_*.json"))])
    return passed


if __name__ == "__main__":
    setup()
    interruptible()
    pilot() if sys.argv[1] == "pilot" else develop()
