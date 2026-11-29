"""Project the frozen two-tier search from synthetic timing and neighbour receipts."""
from math import ceil
from statistics import mean
from unittest.mock import patch

import cd2089_run as generator
import cd2089_banks as banks
from ft1578_runtime import ROOT, pin, read, verify, write
from cg2100_runtime import ARCHIVE, OUT, PORTFOLIO_CAP, SCREEN_CAP, WORK, check

COST = OUT / "EYE_PLAN_COST.json"
CENSUS = ROOT / "results/cribshortlist_2093_20261129/STAGE1.json"


def bank_order():
    archived = read(generator.OUT / "RETAINED.json")
    expected = archived["bank_arrays"]
    path = ROOT / expected["path"]
    if not path.exists():
        replay = WORK / "bank_rebuild"
        replay.mkdir(exist_ok=True)
        path = replay / "BANK_PATTERNS.json"
        with patch.multiple(banks, OUT=replay, WORK=replay):
            banks.inventory()
    actual = verify(expected, path)
    bank = read(path)
    published = read(ROOT / verify(archived["bank_order"])["path"])
    assert len(bank) == len({item["sha256"] for item in bank}) == 8240
    assert all(item["sha256"] == banks.digest(item["pattern"]) for item in bank)
    order = [(row["bank"], row["id"], row["sha256"]) for row in bank]
    assert order == [(group["bank"], *row) for group in published["banks"] for row in group["rows"]]
    return {"file": actual, "manifest": archived["bank_order"], "order_sha256": banks.digest(order),
            "patterns": len(bank)}


def calculate():
    check()
    profile = ARCHIVE / "STAGE1.json"
    rows = read(profile)["range_runs"]
    assert len(rows) == 40 and all(row["status"] == "KEYLESS" and row["width"] == [8, 16]
                                  and row["cap"] == SCREEN_CAP for row in rows.values())
    times = sorted(row["cpu_s"] for row in rows.values())
    census = read(CENSUS)["bank_summaries"]["all"]["conservative_projection"]
    bank = bank_order()
    n = bank["patterns"]
    average = mean(times)
    p90 = times[ceil(.9 * len(times)) - 1]
    guess_mean, guess_p90 = (census[field] for field in ("expected_survivors", "p90_survivors"))
    tier1 = n * average
    rate_p90 = n * p90
    tier2 = guess_mean * PORTFOLIO_CAP
    tier2_p90 = guess_p90 * PORTFOLIO_CAP
    panels = 3
    job_capacity = 48 * 3600 * 2
    mean_total = panels * (tier1 + tier2)
    price_scenario = panels * (rate_p90 + tier2_p90)
    worst = panels * n * (SCREEN_CAP + PORTFOLIO_CAP)
    write(COST, dict(
        status="PROJECTION_ONLY", bank_order=bank, timing_receipt=pin(profile), census_receipt=pin(CENSUS),
        timing={"runs": len(times), "refuted": len(times), "recorded_cpu_s": sum(times),
                "mean_cpu_s": average, "min_cpu_s": times[0], "p90_cpu_s": p90, "max_cpu_s": times[-1],
                "wrong_openings": [{"tag": tag, "sheet": row["sheet"], "cpu_s": row["cpu_s"]}
                                   for tag, row in rows.items()]},
        first_tier=dict(reader="Frozen sp2097-v1 range model, move sizes 8–16 inclusive", per_pattern_cap=SCREEN_CAP,
                        eye_expected_cpu_s=tier1, eye_empirical_p90_rate_scenario_cpu_s=rate_p90,
                        eye_cap_cpu_s=n * SCREEN_CAP,
                        disposition="Advance all non-refuted openings in the saved order. Retain any legal range witness."),
        second_tier=dict(reader="Frozen js2005-v1 portfolio including its own exact-size screen",
                         per_pattern_cap=PORTFOLIO_CAP, expected_survivors=guess_mean, p90_survivors=guess_p90,
                         eye_expected_cpu_s=tier2, eye_p90_cpu_s=tier2_p90,
                         disposition="Run the frozen portfolio for every survivor in saved step 2089 order."),
        controls=dict(recipes=["Zero-double within-body glyph shuffle",
                               "Zero-double suffix shuffle preserving the first 30 glyphs of each body"],
                      matching="Both controls use the same 8,240 openings, ordering, tiers and caps.",
                      costing="Each is charged the same projected shortlist as the target for planning."),
        job=dict(hours=48, workers=2, nominal_cpu_capacity_s=job_capacity,
                 expected_cpu_s=mean_total, p90_rate_and_shortlist_scenario_cpu_s=price_scenario,
                 expected_ideal_wall_hours=mean_total / 7200, price_scenario_ideal_wall_hours=price_scenario / 7200,
                 fits_in_projection=price_scenario <= job_capacity, absolute_cap_cpu_s=worst,
                 absolute_cap_fits=worst <= job_capacity),
        assumptions=["Use the 40 archived timings on two practice sheets as an empirical rate benchmark.",
                     "Transfer step 2093's fixed-size near-neighbour rates to the new range screen. "
                     "Its census includes one true opening, assumes distant wrong openings are refuted, "
                     "and assumes the true opening is uniformly located among the recorded patterns.",
                     "The per-call 90th-percentile rate multiplied by 8,240 is a pricing scenario. "
                     "The shortlisted-count percentile comes from step 2093's transferred model. "
                     "No end-to-end percentile was measured on the range model or on the original puzzle.",
                     "The 48-hour calculation is conditional on these transfer assumptions and available throughput.",
                     "A legal solver witness supports a candidate only after full physical replay and meaningful reading. "
                     "The matched controls must stay keyless. Original puzzle inputs require a passing P31 gate."],
    ))
    return pin(COST)
