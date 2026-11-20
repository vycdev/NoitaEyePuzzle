"""Apply frozen C1 to the distinct union before consulting opened practice answers."""
from pathlib import Path

from ds1484_packets import replay
from kn25_1493_watch import GIB, WORK, checkpoint
from lr1434_score import Model
import pf1474_select as c1
from sc1409_replay_io import parse, pin, read, text_hash, verify, write

FLOOR = -2.46
ENGINES = ("lazy", "eager")


def solution_pool(spec, seals):
    packet = Path(verify(spec["packet"])["path"])
    case = parse(packet)
    c1.ASSETS = WORK / "assets"
    scorer = Model(case) if any(seal["output"] for seal in seals.values()) else None
    arms, unique = {}, {}

    for arm in ENGINES:
        if arm not in seals:
            continue
        seal = seals[arm]
        timing = seal["timing"]
        raw = read(verify(seal["output"])["path"]) if seal["output"] else {}
        startup = raw.get("solver_startup_seconds", 0)
        records = [row for row in raw.get("certificates", []) if
                   row["seconds"] + startup <= timing["budget_seconds"] and row["peak_rss_bytes"] < 4 * GIB]
        assert len(records) <= 400 and not raw.get("replay_rejections", 0)
        flat_ids = set()
        for row in records:
            key = row["witness"]
            flat = replay(case.packet(), key)
            assert c1.verify_key(case, key) == flat
            assert row["text_sha256"] == text_hash(key["plaintext"]) and flat not in flat_ids
            flat_ids.add(flat)
            if flat in unique:
                unique[flat]["engines"].append(arm)
                continue
            unique[flat] = dict(rank=len(unique) + 1, flat=flat, witness=key, engines=[arm],
                                text_sha256=row["text_sha256"], old4=scorer.score(key["plaintext"], 4),
                                S=scorer.score(key["plaintext"], 5))
        peak = timing["peak_rss_bytes"]
        arms[arm] = dict(
            status=raw.get("status", "BEFORE_SNAPSHOT"), watchdog=timing["watchdog"],
            evaluable=bool(raw and timing["reaped"] and timing["watchdog"] in (None, "time")),
            certificates=len(records), first_model_seconds=raw.get("first_model_seconds"),
            first_model_snapshot_upper_seconds=timing.get("first_lazy_model_upper_seconds"),
            first_certificate_seconds=records[0]["seconds"] + startup if records else None,
            complete_sat_models=raw.get("complete_sat_models"),
            partial_replays=raw.get("rejected_partial_models"), replay_rejections=raw.get("replay_rejections", 0),
            peak_rss_bytes=peak, excluded=len(raw.get("certificates", ())) - len(records),
            conflicts=raw.get("sat", {}).get("conflicts"),
        )
    return c1.Pool(packet, case, list(unique.values()), {}), arms


def pick_record(row, folder):
    if row is None:
        return None
    record = c1.summarize_pick(row, "C1", folder)
    record.update(engines=row["engines"], fourgram=row["old4"], S=row["S"], worst_message=row["worst"])
    return record


def select_all(stage, entries, sealed):
    pools, decisions, files = {}, {}, {}
    for label, seals in sealed.items():
        pool, arms = solution_pool(entries[label], seals)
        choice, rule = c1.choose_c1(pool, c1.ranked(pool))
        folder = WORK / "outputs" / f"{stage}_{label}_selection"
        folder.mkdir(exist_ok=True)
        decision = dict(C1=pick_record(choice, folder), rule=rule, distinct=len(pool.entries),
                        readable=sum(row["old4"] >= FLOOR for row in pool.entries))
        path = folder / "decision.json"
        write(path, decision)
        files[label] = pin(path)
        pools[label] = (pool, arms)
        decisions[label] = decision
    checkpoint(stage.upper() + "_DECISIONS", status="SEALED", cases=decisions, files=files)
    return pools, decisions


def grade_all(pools, decisions, answers, minimum):
    grades = {}
    for label, (pool, arms) in pools.items():
        key = answers.get(label)
        reference = replay(pool.case.packet(), key) if key else None
        selected = decisions[label]["C1"]
        for arm, stats in arms.items():
            rows = [row for row in pool.entries if arm in row["engines"]]
            stats["readable"] = sum(row["old4"] >= FLOOR for row in rows)
            stats["best_correct"] = max((sum(x == y for x, y in zip(row["flat"], reference, strict=True))
                                         for row in rows), default=None) if reference is not None else None
        if selected:
            candidate = read(verify(selected["witness"])["path"])
            flat = replay(pool.case.packet(), candidate)
            assert c1.verify_key(pool.case, candidate) == flat
            assert selected["text_sha256"] == text_hash(candidate["plaintext"])
            residual = [i for i, (x, y) in enumerate(zip(flat, reference, strict=True)) if x != y] if reference else None
            selected = dict(selected, correct=len(reference) - len(residual) if reference else None,
                            residual_positions=residual, residuals_certified=len(residual) if reference else None)
        decision = decisions[label]
        passed = bool(selected and reference and selected["correct"] >= minimum)
        silent = (len(arms) == 2 and all(row["evaluable"] for row in arms.values())
                  and selected is None and decision["readable"] == 0) if reference is None else None
        grades[label] = dict(arms=arms, C1=selected, C1_rule=decision["rule"],
                             distinct=decision["distinct"], readable=decision["readable"], passed=passed,
                             null_silent=silent)
    return grades
