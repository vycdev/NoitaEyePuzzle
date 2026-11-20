"""Select from sealed synthetic puzzle pools and grade their legal witnesses."""
from pathlib import Path

from ds1484_packets import replay as independent_replay
from hy1497_case import load_case
from hy1497_grade import FLOOR, decide, eligible, score, solver_output
from hy1497_io import read, text_hash, verify
from hy1497_packets import replay
from lr1434_score import Model
import hy1497_grade
import pf1474_select as c1

from hy3025_inputs import MINIMUM, WORK


def replay_key(case, key):
    assert tuple(key.get("readers", case.readers)) == tuple(case.readers)
    return independent_replay(case.packet(), key)


def evaluate(stage, tag, entry, seals, archive=None):
    c1.verify_key = replay_key
    c1.ASSETS = WORK / "assets"
    hy1497_grade.WORK = WORK
    packet = Path(verify(entry["clause"])["path"])
    case = load_case(packet)
    case.lm, case.source_model = c1.paths(c1.language(case))
    scorer = Model(case)
    arms, stats, cache = {}, {}, {}

    def add(arm, records):
        texts = {}
        for row in records:
            key = row["witness"]
            flat = replay(case.packet(), key)
            assert c1.verify_key(case, key) == flat
            assert row["text_sha256"] == text_hash(key["plaintext"])
            assert flat not in texts
            if flat not in cache:
                cache[flat] = (scorer.score(key["plaintext"], 4), scorer.score(key["plaintext"], 5))
            old4, source = cache[flat]
            texts[flat] = dict(flat=flat, witness=key, text_sha256=row["text_sha256"], old4=old4, S=source)
        arms[arm] = texts

    for arm, seal in seals.items():
        timing = seal["timing"]
        raw = solver_output(seal)
        records = eligible(raw, timing["budget_seconds"])
        assert len(records) <= 400
        add(arm, records)
        stats[arm] = dict(
            status=raw.get("status", "BEFORE_SNAPSHOT"), watchdog=timing["watchdog"],
            peak_rss_bytes=timing["peak_rss_bytes"], certificates=len(records),
            first_model_seconds=raw.get("first_model_seconds"),
            first_certificate_seconds=records[0]["seconds"] + raw["solver_startup_seconds"] if records else None,
            conflicts=raw.get("sat", {}).get("conflicts"),
            reached_search=bool(raw.get("status") == "UNSAT_ROOT" or raw.get("sat", {}).get("decisions", 0)
                                or raw.get("status") in ("UNSAT", "EXHAUSTED", "TEXT_LIMIT")),
            evaluable=bool(raw and timing["reaped"] and timing["watchdog"] in (None, "time")),
            initial_cnf=raw.get("initial_cnf"), final_cnf=raw.get("current_cnf"))

    views = {arm: (arm,) for arm in arms}
    views["primary"] = tuple(arms)
    if archive is not None:
        for arm, item in archive.items():
            raw = solver_output(item) if item["admitted"] else {}
            add(arm, eligible(raw, item["budget_seconds"]))
        views["secondary"] = (*views["primary"], *archive)
        views["prior_replay"] = tuple(archive)

    pools, decisions, files = {}, {}, {}
    for mode, sources in views.items():
        unique = {}
        for arm in sources:
            for flat, row in arms[arm].items():
                if flat in unique:
                    unique[flat]["arms"].append(arm)
                else:
                    unique[flat] = dict(row, rank=len(unique) + 1, arms=[arm])
        pools[mode] = c1.Pool(packet, case, list(unique.values()), {})
        decisions[mode], files[mode] = decide(stage, f"{tag}_{mode}", pools[mode])
    return stats, pools, decisions, files


def grade(stats, views, decisions, truth):
    scores = {}
    for mode, pool in views.items():
        result = score(pool, decisions[mode], truth)
        pick = result["C1"]
        if pick is not None:
            selected = next(row for row in pool.entries if row["text_sha256"] == pick["text_sha256"])
            pick["arms"] = selected["arms"]
        result.update(passed=bool(truth and pick and pick["correct"] >= MINIMUM),
                      wrong=bool(pick and (not truth or pick["correct"] < MINIMUM)),
                      readable_candidates=sum(row["old4"] >= FLOOR for row in pool.entries))
        scores[mode] = result
    return dict(arms={arm: dict(row, **scores[arm]) for arm, row in stats.items()},
                **{name: row for name, row in scores.items() if name not in stats})


def summary(rows, plants, shuffle, view):
    passes = sum(rows[tag][view]["passed"] for tag in plants if tag in rows)
    wrong = sum(rows[tag][view]["wrong"] for tag in plants if tag in rows)
    complete = all(tag in rows and all(arm["evaluable"] for arm in rows[tag]["arms"].values())
                   for tag in (*plants, shuffle))
    null = rows[shuffle][view] if shuffle in rows else None
    silent = bool(null and null["C1"] is None and null["readable_candidates"] == 0
                  and all(arm["evaluable"] for arm in rows[shuffle]["arms"].values()))
    status = "PASS" if complete and passes >= 3 and not wrong and silent else "FAIL" if complete else "INCOMPLETE"
    return dict(status=status, passes=passes, wrong_picks=wrong, shuffle_silent=silent)
