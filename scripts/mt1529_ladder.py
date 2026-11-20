"""Run the registered two-seed ladder and evaluate the frozen cause rule."""
from collections import Counter
from pathlib import Path
import shutil

from mt1529_common import (
    FRACTIONS, HITS, MISSES, NULL, OUT, SEEDS, WORK, checkpoint, git, outputs, read,
    remaining, run_worker, setup, watch, write, GIB,
)


def row_for(name, label, f, seed, mode, timing):
    path = outputs(name)
    row = dict(label=label, fraction=f if mode == "percent" else None,
               mode=mode, seed=seed, status="NOT_LAUNCHED", cap=timing.get("budget_seconds"),
               reaped=timing["reaped"], peak_rss_bytes=timing.get("peak_rss_bytes"),
               free_bytes_before=timing.get("free_bytes_before"), watchdog=timing.get("watchdog"))
    if not timing["reaped"]:
        return row
    row["elapsed"] = timing["awake_seconds"]
    raw = read(path) if path.is_file() else {}
    records = [record for record in raw.get("certificates", ())
               if record["seconds"] + raw["solver_startup_seconds"] <= row["cap"]
               and record["peak_rss_bytes"] < 4 * GIB]
    record = records[0] if records else None
    row.update(status=raw.get("status", "BEFORE_SNAPSHOT"), first=None,
               assumptions=raw.get("assumption_count"), nominal_pins=raw.get("nominal_pins"),
               missing_parent_letter=raw.get("missing_parent_letter"),
               sat=raw.get("sat"), trace=raw.get("trace"))
    if record:
        from ds1484_packets import replay
        from sc1409_replay_io import parse
        spec = read(WORK / "roots.json")[label]
        case = parse(spec["packet"]["path"])
        witness = record["witness"]
        assert len(replay(case.packet(), witness)) == 1027
        truth = read(spec["answer"]["path"])["plaintext"]
        correct = sum(a == b for x, y in zip(witness["plaintext"], truth, strict=True)
                      for a, b in zip(x, y, strict=True))
        row["first"] = dict(seconds=record["seconds"] + raw["solver_startup_seconds"],
                            correct=correct if label != NULL else None,
                            text_sha256=record["text_sha256"])
    return row


def stem(label, f, seed, cap, mode):
    return f"{label}-{mode}-{f}-{seed}-{cap}"


def run(requests, cap, rows, *, minimum_remaining=0):
    pending = iter(requests)

    def slot():
        for label, f, seed, trace, mode in pending:
            name = stem(label, f, seed, cap, mode)
            if name in rows and rows[name]["reaped"]:
                continue
            if remaining() < cap + max(watch.RESERVE, minimum_remaining) or shutil.disk_usage(WORK).free < 6 * GIB:
                timing = dict(reaped=False, budget_seconds=cap)
            else:
                timing = yield run_worker("trace" if trace else "probe", name, cap, label, f, seed, mode)
            row = row_for(name, label, f, seed, mode, timing)
            rows[name] = row
            print(name, row["status"], row.get("first"), flush=True)
            write(OUT / "LADDER_ROWS.json", rows)

    watch.supervise(first=slot(), second=slot())


def waiters(labels, fractions, seeds=SEEDS):
    return [(label, f, seed, f == 0 and seed == SEEDS[0] and label != NULL, "percent")
            for f in fractions for seed in seeds for label in labels]


def decision(rows, cap):
    outcomes = {}
    for label in (*MISSES, *HITS, NULL):
        cells = {f: [rows.get(stem(label, f, seed, cap, "percent")) for seed in SEEDS] for f in FRACTIONS}
        valid = [f for f in FRACTIONS if all(row and row.get("first") for row in cells[f])]
        lower = [f for f in FRACTIONS if not valid or f < min(valid)]
        predictable = all(any(row and row["reaped"] and not row.get("first") and
                              row["status"] != "DROPPED_SECOND_HIT_SEED_FOR_TIME" for row in cells[f])
                          for f in lower)
        outcomes[label] = dict(distance=min(valid, default=None) if predictable else None,
                               distance_bounded=predictable,
                               cells={f: [
                                   None if not row or not row["reaped"] else row["first"] or row["status"]
                                   for row in pair] for f, pair in cells.items()})
    null_rows = [rows.get(stem(NULL, f, seed, cap, "percent")) for f in FRACTIONS[:-1] for seed in SEEDS]
    placebo_clean = all(row and row["reaped"] and not row["watchdog"] == "memory" and not row["first"]
                        for row in null_rows)
    a = all(outcomes[label]["distance"] is not None and outcomes[label]["distance"] <= 10 for label in MISSES)
    features = read(OUT / "ROOT_FEATURES.json")
    largest_hit = max(row["absent_hidden_reads"] for row in features.values() if row["kind"] == "hit")
    b_feature = all(features[label]["absent_hidden_reads"] > largest_hit for label in MISSES)
    b = False
    if placebo_clean and not a and b_feature:
        requests = []
        for label in MISSES:
            f = outcomes[label]["distance"]
            if f is not None:
                for seed in SEEDS:
                    count = rows[stem(label, f, seed, cap, "percent")]["assumptions"]
                    requests.extend(((label, count, seed, False, "move"),
                                     (label, count, seed + 10, False, "count")))
        if len(requests) == 4 * len(MISSES):
            run(requests, cap, rows)
            b = all(row and row["reaped"] and bool(row.get("first")) == (mode == "move")
                    for label, count, seed, _, mode in requests
                    for row in (rows.get(stem(label, count, seed, cap, mode)),))
    early, summaries = {}, {}
    for label in (*MISSES, *HITS):
        row = rows.get(stem(label, 0, SEEDS[0], cap, "percent"), {})
        trace = row.get("trace") or {}
        first = trace.get("first")
        conflicts = (row.get("sat") or {}).get("conflicts", 0)
        if first and conflicts and 10 * first["conflicts"] <= conflicts:
            early[label] = first["kind"]
        if trace:
            samples = trace["checkpoints"]
            totals = {kind: dict(assigned=sum(s[f"{kind}_assigned"] for s in samples),
                                 wrong=sum(s[f"{kind}_wrong"] for s in samples))
                      for kind in ("hidden", "move")}
            for stats in totals.values():
                stats["wrong_fraction"] = stats["wrong"] / stats["assigned"] if stats["assigned"] else None
            other = rows.get(stem(label, 0, SEEDS[1], cap, "percent"), {})
            matched = None
            if row.get("first") and other.get("first"):
                matched = (row["first"]["text_sha256"], row["sat"]["conflicts"]) == (
                    other["first"]["text_sha256"], other["sat"]["conflicts"])
            summaries[label] = dict(first=first, conflicts=conflicts, checkpoints=len(samples),
                                    totals=totals, stock_first_text_and_conflict_match=matched)
    c = max(Counter(early[label] for label in MISSES if label in early).values(), default=0) >= 2
    c_class = early[MISSES[0]] if c else None
    selection = next((name for name, ok in (("A", a), ("B", b), ("C", c)) if ok), None)
    return dict(outcomes=outcomes, cap=cap, placebo_clean=placebo_clean, A=a, B=b, B_feature=b_feature,
                largest_hit_absent_hidden=largest_hit, C=c, early_assignments=early, C_class=c_class,
                traces=summaries, selection=selection if placebo_clean else None)


def ladder():
    rule = OUT / "REMEDY_RULE.md"
    path = rule.relative_to(OUT.parents[1])
    rule_commit = git("log", "-1", "--format=%H", "--", path).decode().strip()
    assert rule.read_bytes() == git("show", f"origin/main:{path}")
    stage_clock = "STAGE1_RESUME" if (OUT / "STAGE1_START.json").is_file() else "STAGE1_START"
    checkpoint(stage_clock, status="RUNNING", preregistration=rule_commit)
    receipt = OUT / "LADDER_ROWS.json"
    rows = read(receipt) if receipt.exists() else {}
    pilot = waiters((MISSES[0], HITS[0]), (0,), (SEEDS[0],))
    run(pilot, 300, rows)
    passed = rows[stem(HITS[0], 0, SEEDS[0], 300, "percent")].get("first")
    cap = 300 if passed else 600
    if not (OUT / "LADDER_PILOT.json").is_file():
        checkpoint("LADDER_PILOT", status="PASS" if passed else "BOOST_TO_600", cap=cap)
    # Establish the shuffle condition and higher distances before backfill.
    # The existing low-fraction snapshots stay part of the same ladder.
    run(waiters((NULL,), (20,)), cap, rows, minimum_remaining=1800)
    run(waiters(MISSES, (20,), (SEEDS[0],)), cap, rows, minimum_remaining=1800)
    required = []
    for label in MISSES:
        for fraction in (10, 20, 40):
            first = rows.get(stem(label, fraction, SEEDS[0], cap, "percent"), {})
            second = rows.get(stem(label, fraction, SEEDS[1], cap, "percent"), {})
            if first.get("first") and not second.get("reaped"):
                required += waiters((label,), (fraction,), (SEEDS[1],))
    run(required, cap, rows, minimum_remaining=1800)
    preliminary = decision(rows, cap)
    if not preliminary["selection"] or remaining() >= 80 * 60:
        run(waiters((*MISSES, NULL), FRACTIONS) +
            waiters(HITS, FRACTIONS, (SEEDS[0],)), cap, rows, minimum_remaining=600)
        run(waiters(HITS, FRACTIONS, (SEEDS[1],)), cap, rows, minimum_remaining=1000)
    result = decision(rows, cap)
    # If a low-rung cell remains open, the later cause cannot displace a
    # possible earlier cause. An observed cap can rule out a two-seed rung.
    if result["selection"] == "C":
        exclusions = [
            all(any((trial := rows.get(stem(label, f, seed, cap, "percent"))) and
                    trial["reaped"] and not trial.get("first") for seed in SEEDS)
                for f in (0, 5, 10))
            for label in MISSES
        ]
        if not any(exclusions):
            result["selection"] = None
            result["earlier_cause_open"] = True
    checkpoint("STAGE1", status="REMEDY_SELECTED" if result["selection"] else "STOP", **result)



def backfill():
    initial = read(OUT / "STAGE1.json")
    rows = read(OUT / "LADDER_ROWS.json")
    cap = initial["cap"]
    requests = (waiters((*MISSES, NULL), (20, 40, 10, 5)) +
                waiters(HITS, FRACTIONS[1:], (SEEDS[0],)) +
                waiters(HITS, FRACTIONS[1:], (SEEDS[1],)))
    run(requests, cap, rows, minimum_remaining=270)
    update = decision(rows, cap)
    assert update["selection"] == initial["selection"], (initial["selection"], update["selection"])
    checkpoint("STAGE1_COMPLETION", status="BACKFILL", **update)


if __name__ == "__main__":
    import sys
    setup()
    if sys.argv[1:] == ["backfill"]:
        backfill()
    else:
        ladder()
