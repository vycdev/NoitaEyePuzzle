"""Extend the six public W272 wrong-opening controls at two longer horizons."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

from solver import BANK, BULK, RESULT, ROOT, engine, fast, fixtures, shared_forecast
from fixtures import ALPHABET, LENGTHS, READERS, SIZE, WIDTH, menu
from run import file_pin, load, save

import near

WORK = BULK / "stress"
HISTORICAL = ROOT / "results/work/W272/near.json"
STAGES = ("prepare", "fit", "64", "full", "score")
CPU = 120.0
SOLVE_CPU = 117.0


@lru_cache(maxsize=1)
def selections():
    source = load(HISTORICAL)
    assert source["bank"] == file_pin(BANK)
    rows = {r["seed"]: r for r in source["rows"] if r["metrics"]["40"]["states"].get("feasible", 0) > 0}
    assert len(rows) == 6 and all(not r["all_64_supplied"] for r in rows.values())
    return rows


def prepare(path, seed):
    row = selections()[seed]
    near.WORK, near.BANK = WORK, BANK
    save(WORK / f"near-{seed}.private.json", row["chosen"])
    near.prepare(path, seed)
    for key in ("prefix", "hold", "answers.private"):
        assert file_pin(path / f"{key}.json.gz") == row["pins"][key]
    generated = load(path / "answers.private.json.gz")
    save(path / "tail.json.gz", [body[WIDTH:] for body in generated["wire"]])


def fit(path, seed, bank):
    prefix_file = path / "prefix.json.gz"
    prefix = load(prefix_file)
    assert prefix["bank"] == file_pin(BANK)
    wire = prefix["wire"]
    fits = engine.census(bank, wire, menu(), SIZE, READERS)
    shared = fits["shared"]
    selected = selections()[seed]
    assert [(i, s) for i, s in enumerate(shared) if s] == [(selected["chosen"]["bank_index"], selected["train_schedules"])]
    checked = fast.physical_bindings(bank, wire, menu(), {"shared": shared, "separate": [[] for _ in bank]}, SIZE, READERS)
    save(path / "fit.sealed.json.gz", {"prefix": file_pin(prefix_file), "fits": shared, "checks": checked})


def predict(path, stage, bank):
    prefix_file, fit_file, tail_file = (path / n for n in ("prefix.json.gz", "fit.sealed.json.gz", "tail.json.gz"))
    prefix, fitted, held = map(load, (prefix_file, fit_file, tail_file))
    assert fitted["prefix"] == file_pin(prefix_file) and prefix["bank"] == file_pin(BANK)
    prior_file = path / "64.sealed.json.gz"
    prior = load(prior_file)["result"] if stage == "full" and (path / "64.time.json").exists() else None
    following = [row[:64 - WIDTH] for row in held] if stage == "64" else held
    result = shared_forecast(bank, prefix["wire"], following, menu(), fitted["fits"], SIZE, READERS, prior=prior, future=True)
    save(path / f"{stage}.sealed.json.gz", {"fit": file_pin(fit_file), "tail": file_pin(tail_file),
                                           "prior": file_pin(prior_file) if prior is not None else None, "result": result})


def score(path, seed, bank, grade):
    receipt = selections()[seed]
    answers = load(path / "answers.private.json.gz")
    actual = engine.encode(answers["full"], ALPHABET)
    planted_schedule = menu()[receipt["chosen"]["schedule_index"]]
    assert [fixtures.reencrypt(body, answers["deck"], planted_schedule) for body in actual] == answers["wire"]
    mirror_a, mirror_b, mirror_d = (SIZE - planted_schedule[0], SIZE - 1 - planted_schedule[1], SIZE - 1 - planted_schedule[2])
    assert [fixtures.reencrypt(body, answers["deck"][::-1], (mirror_a, mirror_b, mirror_d)) for body in actual] == answers["wire"]
    result = {"seed": seed, "schedule_indices": receipt["train_schedules"], "wrong_opener": receipt["chosen"], "horizons": {}}
    for stage in ("64", "full"):
        if not (path / f"{stage}.time.json").exists():
            result["horizons"][stage] = {"disposition": "UNKNOWN", "reason": "case CPU cap or earlier stage"}
            continue
        forecast_path = path / f"{stage}.sealed.json.gz"
        sealed = load(forecast_path)
        assert sealed["fit"] == file_pin(path / "fit.sealed.json.gz") and sealed["tail"] == file_pin(path / "tail.json.gz")
        forecasts = sealed["result"]
        counts = Counter(m["state"] for m in forecasts["memberships"])
        disposition = "legal" if counts["feasible"] else ("UNKNOWN" if counts["unknown"] else "empty")
        grade_all = grade(forecasts["forecast"], [row[WIDTH:] for row in actual])
        blocks = {}
        for label, left, right in (("25–40", 0, 16), ("41–64", 16, 40), ("65+", 40, max(LENGTHS) - WIDTH)):
            blocks[label] = grade([row[left:right] for row in forecasts["forecast"]],
                                  [row[WIDTH + left:WIDTH + right] for row in actual], left)
        status, work, examples = [], Counter(), []
        for m in forecasts["memberships"]:
            work.update(m["stats"])
            status.append({"schedule": m["schedule_index"], "state": m["state"], "stats": m["stats"],
                           "unresolved_forecast_cells": m.get("unknown_cells", 0)})
            if m["state"] == "feasible":
                key, crib = m["physical_witness"], bank[m["member"]]
                candidate = [list(head) + tail for head, tail in zip(crib, key["plaintext"])]
                setting = menu()[m["schedule_index"]]
                for body, wire in zip(candidate, answers["wire"]):
                    assert fixtures.reencrypt(body, key["deck"], setting) == wire[:len(body)]
                examples.append({"schedule": m["schedule_index"], "key": key["deck"],
                                 "witness_cells": sum(map(len, candidate)),
                                 "first_forecast_difference_vs_plant": min(
                                     (j + 1 for row, body in zip(candidate, actual)
                                      for j in range(WIDTH, len(row)) if row[j] != body[j]), default=None)})
        result["horizons"][stage] = {"disposition": disposition, "states": counts, "memberships": status,
                                     "grade": grade_all, "blocks": blocks, "work": work,
                                     "witnesses": examples, "seal": file_pin(forecast_path)}
    save(path / "score.json", result)


def work(seed, stage, timed, get_bank, grade):
    assert seed in selections()
    path = WORK / f"ticket-{seed}"
    path.mkdir(parents=True, exist_ok=True)
    prior = [phase for phase in STAGES[:STAGES.index(stage)] if (path / f"{phase}.time.json").exists()]
    if stage == "prepare":
        operation = lambda: prepare(path, seed)
    elif stage == "fit":
        operation = lambda: fit(path, seed, get_bank())
    elif stage in ("64", "full"):
        operation = lambda: predict(path, stage, get_bank())
    else:
        operation = lambda: score(path, seed, get_bank(), grade)
        if any((path / f"{s}.cap.json").exists() for s in ("64", "full")):
            audited = sum(load(path / f"{phase}.time.json")["cpu_seconds"] for phase in prior)
            save(path / "reserved.time.json", {"cpu_seconds": SOLVE_CPU - audited})
            prior.append("reserved")
    return timed(path, stage, prior, operation, CPU if stage == "score" else SOLVE_CPU)


def run_stress(fork_worker):
    WORK.mkdir(exist_ok=True)
    seeds = list(selections())

    def launch(seed, stage):
        path = WORK / f"ticket-{seed}"
        if any((path / f"{p}.cap.json").exists() for p in STAGES[:2] if p != stage):
            return
        if stage == "full" and (path / "64.cap.json").exists():
            return
        limit = CPU if stage == "score" else SOLVE_CPU
        fork_worker(["worker", "stress", "batch", str(seed), stage], path, stage, limit, f"stress/{seed}")

    with ThreadPoolExecutor(max_workers=2) as pool:
        for stage in STAGES:
            list(pool.map(lambda seed: launch(seed, stage), seeds))
    rows = []
    for seed in seeds:
        path = WORK / f"ticket-{seed}"
        row = load(path / "score.json") if (path / "score.time.json").exists() else {"seed": seed}
        row["timing"] = {p: load(path / f"{p}.time.json") for p in (*STAGES, "reserved")
                         if (path / f"{p}.time.json").exists()}
        row["caps"] = [p for p in STAGES if (path / f"{p}.cap.json").exists()]
        rows.append(row)
    save(RESULT / "late_openers.json", {"historical": file_pin(HISTORICAL), "cpu_cap": CPU, "rows": rows})
