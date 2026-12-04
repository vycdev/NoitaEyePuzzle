#!/usr/bin/env python3
"""Recheck any wrong absent-source side forecast with W272's full deck states."""

import argparse
import signal
import subprocess
import sys
from pathlib import Path

from lift import study
from solver import BULK, RESULT, fast, separate_forecast
from fixtures import HORIZONS, READERS, SIZE, WIDTH, menu
from run import file_pin, load, save

OUT = BULK / "side_control"
COHORT = RESULT / "split_fresh_batch.json"


def recheck(seed):
    source = study.directory("split_fresh", seed)
    target = OUT / f"ticket-{seed}"
    first = load(source / "prefix.json.gz")["wires"]["absent"]
    held = load(source / "hold.json.gz")["absent"]
    fitted = load(source / "fit.sealed.json.gz")["fits"]["absent"]["separate"]
    seal = source / "forecast.sealed.json.gz"
    previous = load(seal)["results"]["absent"]
    bank, settings, queries = study.encoded_bank(), menu(), fast.FastQueries(SIZE, READERS)
    comparisons = {}
    for horizon in HORIZONS:
        proof = separate_forecast(bank, first, [row[:horizon - WIDTH] for row in held],
                                  settings, fitted, queries)
        side = previous[str(horizon)]["separate"]
        assert len(proof["memberships"]) == len(side["memberships"])
        state_matches = 0
        for x, y in zip(proof["memberships"], side["memberships"]):
            assert (x["member"], x["schedule_index"]) == (y["member"], y["schedule_index"])
            assert x["state"] == "unknown" or x["state"] == y["state"]
            state_matches += x["state"] == y["state"]
        for x, y in zip(proof["forecast"], side["forecast"]):
            assert all(p is None or p == q for p, q in zip(x, y))
        comparisons[str(horizon)] = {"matching_membership_dispositions": state_matches,
                                     "training_memberships": len(proof["memberships"]),
                                     "forecast_reproduced": proof["forecast"] == side["forecast"], "work": proof["work"]}
    save(target / "score.json", {"seed": seed, "comparisons": comparisons, "previous_seal": file_pin(seal)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    if args.seed is not None:
        return study.timed(OUT / f"ticket-{args.seed}", "replay", ("prior",), lambda: recheck(args.seed), study.CPU)
    OUT.mkdir(exist_ok=True)
    rows = []
    for entry in load(COHORT)["rows"]:
        separate = entry["arms"]["absent"]["separate"]["horizons"]
        wrong = {h: details["all"]["wrong_cells"] for h, details in separate.items() if details["all"]["wrong"]}
        if not wrong:
            continue
        seed = entry["seed"]
        target = OUT / f"ticket-{seed}"
        target.mkdir()
        prior = sum(t["cpu_seconds"] for t in entry["timing"].values())
        save(target / "prior.time.json", {"cpu_seconds": prior})
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
        if child.returncode in (124, -signal.SIGXCPU):
            rows.append({"seed": seed, "capped": True, "wrong_cells_at_risk": wrong})
            continue
        child.check_returncode()
        score = load(target / "score.json")
        rows.append({**score, "wrong_cells_from_frozen_grade": wrong, "prior_cpu_seconds": prior,
                     "audit_cpu_seconds": load(target / "replay.time.json")["cpu_seconds"]})
    save(RESULT / "side_control.json", {"rows": rows, "split_receipt": file_pin(COHORT), "code": file_pin(Path(__file__))})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
