"""Measure which sealed queries freed enough wrong letters to permit a climb."""
from collections import Counter
from pathlib import Path
import sys

from cl1466_engine import load_case
from lr1434_score import Model
from lr1517_evaluate import answer29
from lr1517_repair import windows
from lr1517_run import file_pool, iter_job
from lr1517_runtime import OUT, PYTHON, WORK, Job, checked, checkpoint, pin, read, setup, supervise

HERE = Path(__file__).resolve()


def diagnose():
    seal = read(OUT / "PILOT_OUTPUTS.json")
    assert seal["status"] == "SEALED"
    layout, truth = answer29("en1")
    evidence = seal["cases"]["en1"]["layouts"][layout]
    request = read(checked(evidence["request"]))
    case = load_case(checked(request["packet"]))
    original = file_pool(case, checked(request["original"]))
    repair = file_pool(case, checked(evidence["alternatives"]), repaired=True)
    state = read(checked(evidence["repair_receipt"]))
    scorer = Model(case)
    ranked = sorted(original, key=lambda row: (-row["S"], row["rank"]))
    reference = [row["witness"] for row in ranked[:20]]
    by_digest = {row["text_sha256"]: row["witness"]["plaintext"] for row in (*original, *repair)}
    offsets, total = [], 0
    for crib in case.crib:
        offsets.append(total)
        total += len(crib)

    totals = Counter()
    best_ceiling = 0
    active = state["seeds"].copy()
    moves = iter(state["accepted"])
    log = iter(state["queries"])
    advance = next(log, None)
    while advance is not None:
        schedules = [windows(scorer, by_digest[digest], reference) for digest in active]
        for ordinal in range(max(map(len, schedules))):
            for seed, schedule in enumerate(schedules):
                if advance is None or ordinal >= len(schedule):
                    continue
                row = advance
                query = schedule[ordinal]
                assert (row["seed"], row["anchor"], row["window"]) == (seed, active[seed], len(query))
                text = by_digest[active[seed]]
                outside_wrong = sum(value != truth[offsets[j]+i] and (j, i) not in query
                                    for j, body in enumerate(text) for i, value in enumerate(body))
                ceiling = len(truth) - outside_wrong
                best_ceiling = max(best_ceiling, ceiling)
                totals["logged_queries"] += 1
                if ceiling > 1000:
                    totals["allow_climb"] += 1
                    totals[f"allow_climb_{row['status']}"] += 1
                if ceiling >= 1007:
                    totals["allow_98_percent"] += 1
                    totals[f"allow_98_percent_{row['status']}"] += 1
                if row["best_S"] is not None and row["best_S"] > row["anchor_S"]:
                    change = next(moves)
                    assert (change["seed"], change["before"]) == (seed, active[seed])
                    active[seed] = change["after"]
                advance = next(log, None)
    assert next(moves, None) is None
    checkpoint("PILOT_DIAGNOSIS", status="GRADED", ceiling=dict(totals, best=best_ceiling),
               method="Count fixed outside-window errors after the seal. Bounds allow arbitrary "
                      "letters inside a window and do not imply exact cipher feasibility.",
               input_seal=pin(OUT / "PILOT_OUTPUTS.json"))


def run():
    folder = WORK / "eval-pilot-diagnose"
    supervise(iter_job(Job(folder, 180, lambda _: [PYTHON, "-B", HERE, "child"])))
    assert read(folder / "child.json")["reaped"]


if __name__ == "__main__":
    setup()
    if sys.argv[1:] == ["child"]:
        diagnose()
    else:
        run()
