"""Grade the copied long puzzle job using its frozen encounter order and C1."""
from collections import Counter
from pathlib import Path

from ds1484_packets import replay
from es1487_long import records
from lg1522_checks import get_case
from lg1522_common import COPY, GIB, LABELS, LONG, MINIMUM, OUT, PLAN, READABLE, THRESHOLDS, WORK
from lg1522_common import checkpoint, python, run_child, setup
from cn1420_stages import MARGIN
from lb1394_common import awake
from lr1434_score import Model, select
from sc1409_replay_io import pin, read, text_hash


def audit_exits(plan, home, progress):
    counts, short_examples = Counter(), {}
    examples = {"en0_00", "fi0_00"}
    for task in plan["tasks"]:
        for attempt in progress["units"][task["id"]]["attempts"]:
            raw_path = home / "outputs" / (attempt["job"] + ".json")
            raw = read(raw_path) if raw_path.exists() else {}
            status = raw.get("status", "NO_SNAPSHOT")
            counts[f'{attempt["status"]} / {status}'] += 1
            if task["id"] in examples:
                timing = read(home / "outputs" / (attempt["job"] + ".timing.json"))
                short_examples[task["id"]] = dict(status=status, charged_seconds=attempt["charged"],
                    budget_seconds=attempt["seconds"], models=raw["complete_sat_models"],
                    returncode=timing["returncode"], raw=pin(raw_path))
    return dict(attempt_status_counts=dict(counts), short_wrong_branches=short_examples)


def c1_diagnostic(model, scores, candidates, all_texts, thresholds):
    if not scores:
        return None
    top = sorted(range(len(scores)), key=lambda index: (-scores[index]["S"], index))[:20]
    texts = [all_texts[scores[index]["sha256"]] for index in top]
    consensus = bytes(Counter(col).most_common(1)[0][0] for col in zip(*texts, strict=True))

    def distance(left, right):
        return sum(x != y for x, y in zip(left, right, strict=True))

    medoid_index = min(range(len(texts)), key=lambda i: distance(texts[i], consensus))
    lead = scores[top[0]]
    return dict(r2_medoid_max_hamming=max(distance(texts[medoid_index], text) for text in texts),
                r2_hamming_limit=int(len(consensus) * 0.02), r2_medoid_old4=scores[top[medoid_index]]["old4"],
                r0_S_gap=lead["S"] - scores[top[1]]["S"] if len(top) > 1 else None, r0_margin=MARGIN,
                r0_leader_old4=lead["old4"], r0_leader_worst=model.worst(
                    candidates[lead["sha256"]]["witness"]["plaintext"]),
                r0_worst_floor=thresholds[model.language])


def true_branch(plan, home, progress, label, truth, deadline):
    tasks = [task for task in plan["tasks"] if task["label"] == label]
    matching = [task for task in tasks if truth["q"][task["slot"]] == task["glyph"]]
    assert len(matching) == 1, label
    branch = matching[0]
    unit = progress["units"][branch["id"]]
    attempts = []
    for attempt in unit["attempts"]:
        raw_path = home / "outputs" / (attempt["job"] + ".json")
        timing_path = home / "outputs" / (attempt["job"] + ".timing.json")
        raw = read(raw_path) if raw_path.exists() else {}
        timing = read(timing_path) if timing_path.exists() else {}
        if timing:
            assert timing["reaped"]
        attempts.append(dict(job=attempt["job"], controller_status=attempt["status"],
                             watchdog=timing.get("watchdog"), rc=timing.get("returncode"),
                             solver_status=raw.get("status"), models=raw.get("complete_sat_models"),
                             certificates=len(records(home, attempt)), budget_seconds=attempt["seconds"],
                             charged_seconds=attempt["charged"], elapsed_solver=raw.get("elapsed"),
                             startup_seconds=raw.get("solver_startup_seconds"),
                             raw=pin(raw_path) if raw else None, timing=pin(timing_path) if timing else None))
    if unit["certificates"]:
        status = "solved"
    elif unit["charged"] >= branch["seconds"] - 1 or attempts[-1]["watchdog"] == "time":
        status = "timed out"
    else:
        status = "ended without a model before budget"
    result = dict(branch, status=status, attempts=attempts, charged_seconds=unit["charged"],
                  certificates=unit["certificates"], best=unit["best"])
    if status == "ended without a model before budget":
        name = "force_" + branch["id"]
        target = WORK / "runs" / f"{name}.json"
        timing = run_child(name, [*python(), "scripts/lg1522_checks.py", "child", label, target, branch["id"]],
                           240, deadline)
        assert timing["rc"] == 0, (name, timing)
        result["forced_rebuild"] = dict(read(target), timing=timing)
        last = attempts[-1]
        result["failure_detail"] = (
            "premature CAPPED exit" if last["solver_status"] == "CAPPED" else
            "SAT rebuild contradicts the original UNSAT claim" if
            last["solver_status"] in ("UNSAT", "UNSAT_ROOT") and result["forced_rebuild"]["status"] == "SAT"
            else "see original exit status and forced-key result"
        )
    return result


def grade_case(plan, home, progress, label, deadlines):
    case, _, truth = get_case(label)
    packet = case.packet()
    reference = replay(packet, truth) if truth else None
    candidates, all_texts = {}, {}
    branch_counts = Counter()
    for task in plan["tasks"]:
        if task["label"] != label:
            continue
        unit = progress["units"][task["id"]]
        assert unit["done"]
        for attempt in unit["attempts"]:
            for row in records(home, attempt):
                key = row["witness"]
                text = replay(packet, key)
                digest = text_hash(key["plaintext"])
                assert digest == row["text_sha256"]
                assert key["q"][task["slot"]] == task["glyph"]
                branch_counts[task["id"]] += 1
                all_texts.setdefault(digest, text)
                if len(candidates) < plan["text_cap_per_branch"]:
                    candidates.setdefault(digest, row)
        assert branch_counts[task["id"]] == unit["certificates"]

    model = Model(case)
    indices, scores = select(model, list(candidates.values()), deadlines["thresholds"])

    def correct(text):
        return sum(a == b for a, b in zip(text, reference, strict=True))

    index = indices["C1"]
    pick = None
    if index is not None:
        digest = list(candidates)[index]
        assert scores[index]["sha256"] == digest
        witness = candidates[digest]["witness"]
        text = replay(packet, witness)
        residuals = [i for i, (a, b) in enumerate(zip(text, reference, strict=True)) if a != b] if reference else None
        pick = dict(scores[index], correct=correct(text) if reference else None, exact_messages=9,
                    residual_positions=residuals, residuals_certified=len(residuals) if reference else None,
                    witness_key_sha256=text_hash([witness["q"], *witness["T"]]),
                    selector="R2" if indices["R2"] is not None else "R0_guarded")
    best = max(map(correct, all_texts.values()), default=None) if reference else None
    pool_best = max((correct(all_texts[digest]) for digest in candidates), default=None) if reference else None
    readable = sum(row["old4"] >= READABLE for row in scores)
    all_readable = readable
    if label == "null":
        for digest, flat in all_texts.items():
            if digest in candidates:
                continue
            text, start = [], 0
            for line in case.crib:
                text.append(flat[start:start + len(line)])
                start += len(line)
            all_readable += model.score(text, 4) >= READABLE
    branch = true_branch(plan, home, progress, label, truth, deadlines["stage"]) if truth else None
    qualifies = bool(pick and reference and pick["correct"] >= MINIMUM)
    if not truth:
        cause = None
    elif branch["status"] == "ended without a model before budget":
        cause = "soundness"
    elif qualifies:
        cause = None
    elif (pool_best or 0) >= MINIMUM:
        cause = "selection"
    else:
        cause = "search"
    return dict(certificates=sum(branch_counts.values()), unique_certificates=len(all_texts),
                scored=len(candidates), readable=readable, all_readable=all_readable, best=best,
                pool_best=pool_best, C1=pick, qualifies=qualifies, cause=cause, true_branch=branch,
                C1_diagnostic=c1_diagnostic(model, scores, candidates, all_texts, deadlines["thresholds"]),
                branches_searched=sum(task["label"] == label for task in plan["tasks"]),
                nonempty_branches=dict(branch_counts))


def main():
    setup()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    stage_deadline = awake() + 45 * 60
    checkpoint("STAGE1_START", cap_seconds=2700)
    plan = read(PLAN)
    home = COPY / LONG / "generated"
    progress = read(home / "PROGRESS.json")
    archived = read(home / "RESULT.json")
    protocol = pin(PLAN)["sha256"]
    assert progress["protocol_sha256"] == archived["protocol_sha256"] == protocol
    assert progress["finished"] and archived["finished"] and not progress["active"]
    assert len(plan["tasks"]) == len(progress["units"]) == 149
    deadlines = dict(stage=stage_deadline, thresholds=read(THRESHOLDS)["scoring_rule"]["thresholds"])
    rows = {}
    for label in LABELS:
        assert awake() < stage_deadline
        row = rows[label] = grade_case(plan, home, progress, label, deadlines)
        old = archived["cases"][label]
        assert row["unique_certificates"] == old["certificates"]
        assert row["best"] == old["best_certified_characters"]
        assert row["readable"] == old["readable"]
        assert row["scored"] == old["scored"]
        assert (row["C1"] is None) == (old["C1"] is None)
        if row["C1"]:
            assert all(row["C1"][field] == value for field, value in old["C1"].items())
    passes = sum(row["qualifies"] for row in rows.values())
    silent = rows["null"]["C1"] is None and rows["null"]["all_readable"] == 0
    checkpoint("STAGE1", status="PASS" if passes >= 3 and silent else "FAIL", passes=passes,
               shuffle_silent=silent, cases=rows, protocol_sha256=protocol,
               progress=pin(home / "PROGRESS.json"), archived_result=pin(home / "RESULT.json"),
               archived_grade_reproduced=True, exits=audit_exits(plan, home, progress))


if __name__ == "__main__":
    main()
