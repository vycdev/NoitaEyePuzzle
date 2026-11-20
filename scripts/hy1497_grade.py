"""Replay certificates and apply the same frozen C1 used at two-fifths known."""
from pathlib import Path

from hy1497_case import load_case
from hy1497_io import pin, read, text_hash, verify, write
from hy1497_packets import replay
from hy1497_watch import GIB, WORK, checkpoint
from lr1434_score import Model
import pf1474_select as c1

FLOOR = -2.46


def solver_output(seal):
    return read(verify(seal["output"])["path"]) if seal["output"] else {}


def eligible(raw, cap):
    startup = raw.get("solver_startup_seconds", 0)
    return [row for row in raw.get("certificates", ()) if row["seconds"] + startup <= cap
            and row["peak_rss_bytes"] < 4 * GIB]


def solution_pool(entry, raw, cap, archives=()):
    packet = Path(verify(entry["clause"])["path"])
    case = load_case(packet)
    case.lm, case.source_model = c1.paths(c1.language(case))
    unique = {}
    production = eligible(raw, cap)
    if production or archives:
        scorer = Model(case)
        for row in (*production, *archives):
            key = row["witness"]
            flat = replay(case.packet(), key)
            assert c1.verify_key(case, key) == flat
            assert row["text_sha256"] == text_hash(key["plaintext"])
            if flat not in unique:
                unique[flat] = dict(rank=len(unique) + 1, flat=flat, witness=key,
                                    text_sha256=row["text_sha256"], old4=scorer.score(key["plaintext"], 4),
                                    S=scorer.score(key["plaintext"], 5))
    if not archives:
        assert len(unique) == len(production) <= 400
    return c1.Pool(packet, case, list(unique.values()), {})


def decide(prefix, name, pool):
    choice, rule = c1.choose_c1(pool, c1.ranked(pool))
    folder = WORK / "outputs" / f"{prefix}_{name}_selection"
    folder.mkdir(exist_ok=True)
    selected = c1.summarize_pick(choice, "C1", folder)
    if selected:
        selected.update(fourgram=choice["old4"], S=choice["S"], worst_message=choice["worst"])
    row = dict(C1=selected, rule=rule, distinct=len(pool.entries),
               readable=sum(item["old4"] >= FLOOR for item in pool.entries))
    path = folder / "decision.json"
    write(path, row)
    return row, pin(path)


def answers(entries):
    return {label: read(verify(entry["answer"])["path"]) for label, entry in entries.items() if "answer" in entry}


def score(pool, decision, answer):
    reference = replay(pool.case.packet(), answer) if answer else None
    pick = decision["C1"]
    if pick is not None:
        key = read(verify(pick["witness"])["path"])
        flat = replay(pool.case.packet(), key)
        assert c1.verify_key(pool.case, key) == flat and pick["text_sha256"] == text_hash(key["plaintext"])
        assert any(row["flat"] == flat for row in pool.entries)
        diffs = [i for i, (x, y) in enumerate(zip(flat, reference, strict=True)) if x != y] if reference else None
        pick = dict(pick, correct=len(reference) - len(diffs) if reference else None,
                    residual_positions=diffs, residuals_certified=len(diffs) if reference else None)
    return dict(best_correct=max((sum(x == y for x, y in zip(row["flat"], reference, strict=True))
                                  for row in pool.entries), default=None) if reference else None,
                C1_rule=decision["rule"], C1=pick, readable=decision["readable"], distinct=decision["distinct"])


def pick_all(prefix, entries, seals, pilot=False):
    decisions, files, pools = {}, {}, {}
    for name, seal in seals.items():
        entry = entries[seal["case"]]
        raw = solver_output(seal)
        cap = seal["timing"]["budget_seconds"]
        views = {"full": cap}
        if pilot and cap > 600:
            views["600"] = 600
        decisions[name], files[name], pools[name] = {}, {}, {}
        for view, budget in views.items():
            pool = solution_pool(entry, raw, budget)
            row, receipt = decide(prefix, name + "_" + view, pool)
            decisions[name][view], files[name][view], pools[name][view] = row, receipt, pool
    checkpoint(prefix.upper() + "_DECISIONS", status="SEALED", cases=decisions, files=files)
    return decisions, pools


def grade_all(seals, decisions, pools, keys, minimum):
    grades = {}
    for name, seal in seals.items():
        timing = seal["timing"]
        raw = solver_output(seal)
        startup = raw.get("solver_startup_seconds", 0)
        first = raw.get("first_model_seconds")
        label = seal["case"]
        result = dict(case=label, arm=seal["arm"], budget_seconds=timing["budget_seconds"],
                      watchdog=timing["watchdog"], status=raw.get("status", "BEFORE_SNAPSHOT"),
                      evaluable=bool(raw and timing["reaped"] and timing["watchdog"] in (None, "time")),
                      conflicts=raw.get("sat", {}).get("conflicts"), complete_sat_models=raw.get("complete_sat_models"),
                      partial_replays=raw.get("rejected_partial_models"), peak_rss_bytes=timing["peak_rss_bytes"],
                      initial_peak_rss_bytes=raw.get("initial_peak_rss_bytes"),
                      build_seconds=raw.get("build_and_root_seconds"), initial_cnf=raw.get("initial_cnf"),
                      final_cnf=raw.get("current_cnf"), topology=raw.get("topology"))
        grades[name] = result
        for view, pool in pools[name].items():
            cap = result["budget_seconds"] if view == "full" else 600
            available = eligible(raw, cap)
            stats = score(pool, decisions[name][view], keys.get(label))
            stats.update(first_model_seconds=first if first is not None and first <= cap else None,
                         first_certificate_seconds=available[0]["seconds"] + startup if available else None,
                         certificates=len(available))
            assert stats["distinct"] == len(available)
            if view == "600":
                checkpoint_600 = raw.get("at_600")
                stats["closest_checkpoint"] = checkpoint_600
            pick = stats["C1"]
            stats["passed"] = bool(pick and pick["correct"] is not None and pick["correct"] >= minimum)
            stats["null_silent"] = (result["evaluable"] and pick is None and stats["readable"] == 0
                                    if label not in keys else None)
            result[view] = stats
    return grades
