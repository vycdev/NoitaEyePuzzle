"""Grade independent nine-message replays under frozen C1 and C1-P."""
from pathlib import Path

from ep1490_watch import GIB, Job, WORK, checkpoint, remaining, supervise
from cl1466_engine import load_case
from ds1484_packets import replay
from lr1434_score import Model
from pf1474_select import Pool, choose_c1, clause_pool, ranked, select_proved, summarize_pick
from sc1409_replay_io import pin, read, text_hash, verify, write

TEXTFIRST = Path("results/textfirst38_1485_20261119")
FLOOR = -2.46


def empty_result(seal):
    info = {"certificates": []}
    if seal["output"]:
        info = read(verify(seal["output"])["path"])
    return info


def pool_for(entry, seal):
    path = Path(entry["clause"]["path"])
    raw = empty_result(seal)
    if not raw["certificates"]:
        return Pool(path, load_case(path), [], {})
    return clause_pool(path, seal["output"]["path"], seal["timing"]["budget_seconds"])


def decisions(prefix, pools, entries, use_proofs):
    def lane(labels):
        result = {}
        for label in labels:
            pool = pools[label]
            folder = WORK / "outputs" / f"{prefix}_{label}_selection"
            folder.mkdir(exist_ok=True)
            if not use_proofs:
                primary, rule = choose_c1(pool, ranked(pool))
                result[label] = dict(C1=rule, C1_pick=summarize_pick(primary, "C1", folder),
                                     C1_P_pick=None, status="PILOT_C1", attempts=[])
                write(folder / "decision.json", result[label])
                continue
            selector = select_proved(pool, folder, published_root=Path(entries[label]["root"]["path"]))
            report = None
            try:
                while True:
                    task = selector.send(report)
                    if remaining() < task.cap + 300:
                        result[label] = dict(C1="abstain", C1_pick=None, C1_P_pick=None,
                                             status="TIME_LIMIT", attempts=[])
                        write(folder / "decision.json", result[label])
                        break
                    name = f"{prefix}_{label}_{task.directory.name}"
                    task.directory.mkdir(parents=True, exist_ok=True)
                    timing = yield Job(name, task.cap, task.command)
                    reason = {"memory": "RSS_4_GiB", "time": "AWAKE_TIMEOUT", None: None}
                    report = dict(timing, watchdog=reason[timing["watchdog"]])
                    write(task.directory / "child.json", report)
            except StopIteration as done:
                result[label] = done.value
            finally:
                selector.close()
        return result

    tags = list(pools)
    done = supervise(**{str(i): lane(tags[i::2]) for i in range(min(len(tags), 2))})
    return {label: row for group in done.values() for label, row in group.items()}


def grade_panel(prefix, entries, seals, *, use_proofs, answers=None):
    pools = {label: pool_for(entries[label], item) for label, item in seals.items()}
    decisions_ = decisions(prefix, pools, entries, use_proofs)
    checkpoint(prefix.upper() + "_DECISIONS", status="SEALED",
               cases={label: pin(WORK / "outputs" / f"{prefix}_{label}_selection/decision.json") for label in seals})
    if callable(answers):
        answers = answers()
    grades = {}
    for label, seal in seals.items():
        pool, decision = pools[label], decisions_[label]
        raw, timing = empty_result(seal), seal["timing"]
        reference = None
        source = WORK / "answers" / f"{label}.json"
        if answers is not None:
            key = answers.get(label)
            reference = replay(pool.case.packet(), key) if key else None
        elif not label.startswith("null_"):
            reference = replay(pool.case.packet(), read(source))
        distances = {}
        for row in pool.entries:
            flat = replay(pool.case.packet(), row["witness"])
            assert flat == row["flat"] and row["text_sha256"] == text_hash(row["witness"]["plaintext"])
            if reference is not None:
                distances[flat] = sum(x != y for x, y in zip(flat, reference, strict=True))

        def grade_pick(pick):
            if pick is None:
                return None
            flat = replay(pool.case.packet(), read(verify(pick["witness"])["path"]))
            assert flat in {row["flat"] for row in pool.entries}
            residuals = None if reference is None else [i for i, (x, y) in enumerate(
                zip(flat, reference, strict=True)) if x != y]
            return dict(correct=None if residuals is None else 1027 - len(residuals),
                        exact_messages=9, residuals_certified=None if residuals is None else len(residuals),
                        residual_positions=residuals, text_sha256=pick["text_sha256"])

        readable = sum(row["old4"] >= FLOOR for row in pool.entries)
        startup = raw.get("solver_startup_seconds", 0)
        eligible = [row for row in raw["certificates"] if row["seconds"] + startup <= timing["budget_seconds"]
                    and row["peak_rss_bytes"] < 4 * GIB]
        assert len(eligible) == len(pool.entries) <= 400
        assert not raw.get("replay_rejections", 0)
        evaluable = bool(seal["output"] and timing["reaped"] and timing["watchdog"] in (None, "time"))
        grades[label] = dict(
            status=raw.get("status", "BEFORE_SNAPSHOT"), watchdog=timing["watchdog"], evaluable=evaluable,
            first_model_seconds=raw.get("first_model_seconds"), complete_sat_models=raw.get("complete_sat_models"),
            first_certificate_seconds=eligible[0]["seconds"] + startup if eligible else None,
            certificates=len(eligible), replay_rejections=raw.get("replay_rejections"),
            best_correct=1027 - min(distances.values()) if distances else None,
            C1=grade_pick(decision["C1_pick"]), C1_P=grade_pick(decision["C1_P_pick"]),
            C1_rule=decision["C1"], C1_P_status=decision["status"], proof_attempts=decision["attempts"],
            readable_pool=readable, null_silent=evaluable and not readable and decision["C1_pick"] is None
            and decision["C1_P_pick"] is None and decision["status"] != "TIME_LIMIT" if reference is None else None,
            conflicts=raw.get("sat", {}).get("conflicts"), peak_rss_bytes=timing["peak_rss_bytes"],
            initial_rss_bytes=raw.get("initial_peak_rss_bytes"), build_seconds=raw.get("build_and_root_seconds"),
            initial_cnf=raw.get("initial_cnf"), final_cnf=raw.get("current_cnf"))
    return grades


def previous_trials(labels, entries, baseline_1488):
    comparisons = {}
    historical = read(TEXTFIRST / "STAGE2.json")["cases"]
    for label in labels:
        data = historical[label]
        before = {key: data[key] for key in ("certificates", "first_seconds", "best_correct", "C1", "C1_P")}
        before["peak_rss_bytes"] = read(verify(data["child"])["path"])["peak_rss_bytes"]
        case = load_case(entries[label]["clause"]["path"])
        truth = replay(case.packet(), read(WORK / "answers" / f"{label}.json"))
        model = Model(case)
        arms = baseline_1488(label)
        for row in arms.values():
            pool = pool_for(entries[label], dict(output=row["output"], timing={"budget_seconds": 600}))
            picked, rule = choose_c1(pool, ranked(pool))
            assert len(pool.entries) == row["certificates"]
            row.update(best_correct=max((sum(x == y for x, y in zip(item["flat"], truth, strict=True))
                                         for item in pool.entries), default=None),
                       C1=sum(x == y for x, y in zip(picked["flat"], truth, strict=True)) if picked else None,
                       C1_rule=rule, readable_pool=sum(model.score(item["witness"]["plaintext"], 4) >= FLOOR
                                                     for item in pool.entries))
        comparisons[label] = {"1485": before, "1488": arms}
    return comparisons
