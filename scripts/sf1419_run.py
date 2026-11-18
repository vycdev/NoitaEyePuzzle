"""Run the pre-registered SELECTFI replay, diagnosis and comparison."""
import argparse
from collections import Counter
import subprocess

from sf1419_common import (
    FLOOR, GUARD, MIN_CORRECT, RESULT, ROOT, RULES, TOTAL, UNAVAILABLE,
    checkpoint, decide, floors, load, returns, save, verify,
)
from sf1419_pools import pools


def same(got, expected, context):
    if got != expected:
        raise AssertionError(f"{context}: expected {expected!r}, got {got!r}")


def historical_decision(computed, expected, context):
    same(computed["status"], "return" if expected["returned"] else "abstain", context)
    if expected["returned"]:
        same(computed["reencrypted"], True, context)
    same(computed.get("text_sha256"), expected["text_sha256"], context)
    same(computed.get("correct"), expected["correct"], context)


def replay_row(pool, info, choices, grades):
    historical = pool.historical
    tag = pool.identity()
    if pool.cohort == "1394 cutoffs":
        raw, graded = historical["frozen"], historical["grade"]
        same(grades["R2"]["status"], raw["r2"], tag)
        same(grades["R2"]["status"], graded["r2"], tag)
        same(pool.count, raw["certificates"], tag)
        same(sum(row.four >= FLOOR for row in pool.rows), raw["readable_certificates"], tag)
        top = sorted(pool.rows, key=lambda row: (-row.five, row.rank))[:20]
        same([row.rank for row in top], raw["top_ranks"], tag)
        if raw["r2"] == "return":
            same(choices["R2"].meta(), raw["selected"], tag)
            same(grades["R2"]["correct"], graded["correct"], tag)
            same(grades["R2"]["reencrypted"], True, tag)
        same(graded["certificates"], pool.count, tag)
        return ["R2"]

    if pool.cohort == "1413 practice":
        same(pool.count, historical["certificates_in_budget"], tag)
        for rule, source in (("R2", "R2"), ("C2", "guarded_R0")):
            selected = historical["returns"][source]
            same(grades[rule]["status"], "return" if selected else "abstain", tag)
            if selected:
                same(grades[rule]["reencrypted"], True, tag)
                same(choices[rule].meta(), {key: selected[key] for key in choices[rule].meta()}, tag)
                same(grades[rule]["correct"], historical["accuracy"][source]["correct"], tag)
        if pool.count:
            same(choices["R0"] is not None, historical["r0_before_guard"], tag)
        return ["R2", "guarded R0", "R0 return flag"]

    if pool.cohort == "1414 W4":
        same(info["best_saved"], historical["best_correct"] if not pool.null else None, tag)
        same(sum(row.four >= FLOOR for row in pool.rows), historical["old4_floor_hits"], tag)
        for rule, source in (("R2", "R2"), ("C2", "R0_guard")):
            selected = historical["selections"][source]
            same(grades[rule]["status"], "return" if selected else "abstain", tag)
            if selected:
                same(grades[rule]["reencrypted"], True, tag)
                same(choices[rule].meta(), {key: selected[key] for key in choices[rule].meta()}, tag)
                same(grades[rule]["correct"], selected["correct"], tag)
        return ["R2", "guarded R0"]

    if pool.historical is None:
        return []

    old, guard, frozen = (historical[name] for name in ("old", "guard", "freeze"))
    same(pool.count, frozen["total"], tag)
    same(pool.retained, frozen["retained"], tag)
    same(old["rules"]["R0"]["returned"], guard["rules"]["R0"]["returned"], tag)
    same(old["rules"]["R0"]["text_sha256"], guard["rules"]["R0"]["text_sha256"], tag)
    if pool.rows is None:
        return []
    same(info["best_saved"], frozen["best"], tag)
    same(sum(row.four >= FLOOR for row in pool.rows if row.text is not None), old["at_floor"], tag)
    historical_decision(grades["R0"], old["rules"]["R0"], (tag, "R0"))
    historical_decision(grades["C2"], guard["rules"]["worst_message"], (tag, "guarded R0"))
    composite = grades["R2"] if grades["R2"]["status"] == "return" else grades["R0"]
    historical_decision(composite, old["rules"]["R2R0"], (tag, "R2R0"))
    if historical["r2"]:
        historical_decision(grades["R2"], historical["r2"]["rules"]["R2"], (tag, "R2"))
    return ["R0", "guarded R0", "R2R0"] + (["R2"] if historical["r2"] else [])


def base(pool):
    info = pool.info()
    if pool.rows is None:
        historical = pool.historical["freeze"]
        best = historical["best"]
        info["best_saved"] = best
        info["truth_present"] = bool(best is not None and best >= MIN_CORRECT)
        return info, dict.fromkeys(RULES, UNAVAILABLE), None
    options, diagnostic = decide(pool.rows, pool.packet)
    return info, options, diagnostic


def stage0():
    begin = checkpoint("stage 0 replay begin")
    results = []
    for pool in pools():
        info, choices, diagnostic = base(pool)
        grades = returns(choices, pool.packet, pool.family, pool.groups)
        matched = replay_row(pool, info, choices, grades)
        record = dict(info, stored_decisions_matched=matched,
                      baseline={name: grades[name] for name in ("R2", "R0", "C2") if name in grades})
        if pool.cohort in ("1394 cutoffs", "1414 W4") and diagnostic is not None:
            record["R2_diagnosis"] = diagnostic
        results.append(record)
    counts = Counter(row["source"] for row in results)
    save(RESULT / "STAGE0.json", dict(begin=begin, end=checkpoint("stage 0 replay checkpoint"),
                                      rows=results, source_counts=counts,
                                      status="PARTIAL_INPUT_SCOPE" if counts["nonempty pool pinned outside input allowlist"] else "PASS"))


def stage1():
    start = checkpoint("stage 1 diagnosis begin")
    rows = load(RESULT / "STAGE0.json")["rows"]
    examples = [row for row in rows if "R2_diagnosis" in row
                and (row["case"] in ("1389_fi1", "fi1_50_3600") or
                     row["language"] == "en" and row["baseline"]["R2"]["status"] == "return")]
    save(RESULT / "STAGE1.json", dict(begin=start, end=checkpoint("stage 1 diagnosis checkpoint"), rows=examples))


def removed(pool):
    # Decide on witnesses actually saved. Then check that any ranks with
    # metadata alone cannot change the decision on the full cutoff population.
    keep = [row for row in pool.rows if row.correct is not None and row.correct < MIN_CORRECT]
    possible = [row for row in pool.rows if row.correct is None or row.correct < MIN_CORRECT]
    retained, _ = decide(keep, pool.packet)
    if not any(row.four >= FLOOR for row in possible):
        return dict.fromkeys(RULES), retained
    choices = dict(retained)
    ranked = sorted(possible, key=lambda row: (-row.five, row.rank))
    if any(row.correct is None for row in ranked[:20]):
        choices["R2"] = UNAVAILABLE
    if any(row.correct is None for row in ranked[:2]):
        choices["C2"] = UNAVAILABLE
    if min(possible, key=lambda row: row.rank).correct is None:
        choices["C3"] = UNAVAILABLE
    choices["C1"] = choices["C2"] if choices["R2"] is None else choices["R2"]
    return {rule: choices[rule] for rule in RULES}, retained


def table(items, section):
    empty = dict(pass98=0, exact=0, false_accepts=0, abstentions=0, unavailable=0)
    counts = {rule: {lang: Counter(empty) for lang in ("en", "fi")} for rule in RULES}
    for row in items:
        if section not in row:
            continue
        for rule, grade in row[section].items():
            if rule not in counts:
                continue
            target = counts[rule][row["language"]]
            state = grade["status"]
            if state == "abstain":
                target["abstentions"] += 1
            elif state == UNAVAILABLE:
                target["unavailable"] += 1
            elif grade["false_accept"]:
                target["false_accepts"] += 1
            else:
                target["pass98"] += 1
                target["exact"] += grade["correct"] == TOTAL
    return counts


def published_protocol():
    path = RESULT / "PROTOCOL.json"
    relative = path.relative_to(ROOT)
    actual = subprocess.check_output(["git", "show", f"origin/main:{relative}"], cwd=ROOT, timeout=30)
    assert actual == path.read_bytes(), "Protocol bytes must be published before comparison"
    return subprocess.check_output(
        ["git", "log", "-1", "--format=%H", "origin/main", "--", str(relative)],
        text=True, cwd=ROOT, timeout=30).strip()


def hard_negatives():
    # The tracked receipt gives marginals for the word-score floor and worst
    # message floor. The joint scores are outside the step's input allowlist.
    # Report sharp marginal bounds for a singleton reading-score challenge.
    selection = load(GUARD / "SELECTION.json")
    evaluated = load(verify(selection["evaluation"], GUARD / "STAGE2.json"))
    control = load(verify(evaluated["calibration"], GUARD / "STAGE1.json"))["results"]
    out = []
    for fold in ("fit", "check"):
        for lang in ("en", "fi"):
            stricter = control["four_gram"][fold][lang]["negative"]
            worst = control["worst_message"][fold][lang]["negative"]
            total = stricter["total"]
            assert total == worst["total"]
            baseline = [stricter["accepted"], total]
            gated = [max(0, stricter["accepted"] + worst["accepted"] - total), worst["accepted"]]
            out.append(dict(fold=fold, language=lang, negatives=total, R2=baseline, C1=baseline,
                            C2=gated, C3=gated))
    saved = load(ROOT / "results/bankfinish_1396_20261118/GRADE_SEARCH_EN_b.json")
    assert not saved["rules"]["R2"]["returned"] and saved["best_correct"] == 989
    rejected = next(row for row in evaluated["saved_grades"] if row["tag"] == "SEARCH_EN_b")
    assert rejected["guard_quality"]["worst_message"] < floors()["en"]
    return dict(calibration_singletons=out, row_scores="outside input allowlist",
                interpretation="Ranges count readiness to return a singleton by readability. "
                "These calibration perturbations are not puzzle certificates and have no legal re-encryption.",
                wrong_only_pool=dict(case="SEARCH_EN_b", count=3, best=989,
                                     R2="abstain", C1="abstain", C2="abstain", C3=UNAVAILABLE,
                                     evidence="stored R2 and guarded R0 decisions, first-certificate scores unavailable"))


def stage2():
    begin = checkpoint("stage 2 scoring begin")
    protocol = published_protocol()
    before = load(RESULT / "STAGE0.json")
    assert (RESULT / "STAGE1.json").is_file()
    graded = []
    for pool, prior in zip(pools(), before["rows"], strict=True):
        info, choices, _ = base(pool)
        same(info, {key: prior[key] for key in info}, pool.identity())
        grades = returns(choices, pool.packet, pool.family, pool.groups)
        data = dict(info, grades={rule: grades[rule] for rule in RULES})
        if pool.rows is not None and info["truth_present"]:
            full, retained = removed(pool)
            data["truth_removed"] = returns(full, pool.packet, pool.family, pool.groups)
            if any(choice == UNAVAILABLE for choice in full.values()):
                data["truth_removed_retained_only"] = returns(retained, pool.packet, pool.family, pool.groups)
            data["removed_witnesses"] = sum((row.correct or 0) >= MIN_CORRECT for row in pool.rows)
        elif info["truth_present"] or (pool.count and not pool.null and info["truth_present"] is None):
            data["truth_removed"] = dict.fromkeys(RULES, dict(status=UNAVAILABLE))
        graded.append(data)

    nulls = [row for row in graded if row["null"] and row["case"] != "wrong_prefix"]
    main = table(graded, "grades")
    no_truth = table(graded, "truth_removed")
    hard = hard_negatives()
    extra, lost = {}, {}
    for name in ("C1", "C2", "C3"):
        extra[name] = [f'{row["case"]}@{row["cutoff"]}' for row in graded
                       if row["language"] == "fi" and row["grades"]["R2"]["status"] == "abstain"
                       and row["grades"][name]["status"] == "return" and not row["grades"][name]["false_accept"]]
        lost[name] = [f'{row["case"]}@{row["cutoff"]}' for row in graded
                      if row["grades"]["R2"]["status"] == "return" and row["grades"][name]["status"] == "abstain"]
    failures = {}
    for rule in ("C1", "C2"):
        failures[rule] = {
            "observed_false_accepts": sum(main[rule][lang]["false_accepts"] +
                                          no_truth[rule][lang]["false_accepts"] for lang in ("en", "fi")),
            "observed_R2_losses": len(lost[rule]),
            "extra_Finnish": len(extra[rule]),
            "incomplete_required_controls": True,
        }
        assert failures[rule]["observed_false_accepts"] or failures[rule]["observed_R2_losses"]
    save(RESULT / "STAGE2.json", dict(begin=begin, end=checkpoint("stage 2 scoring checkpoint"),
                                      protocol_commit=protocol, totals=main, nulls=table(nulls, "grades"),
                                      truth_removed=no_truth, truth_removed_retained_only=table(graded, "truth_removed_retained_only"),
                                      hard_negatives=hard, extra_finnish=extra, losses_vs_R2=lost,
                                      eligibility="NO_AMENDMENT", eligibility_checks=failures, rows=graded))
    save(RESULT / "DECISION.json", dict(checkpoint=checkpoint("stage 3 skipped"),
                                       fg1412_primary="R2", amendment=False, eligibility_checks=failures))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("0", "1", "2"))
    {"0": stage0, "1": stage1, "2": stage2}[parser.parse_args().stage]()
