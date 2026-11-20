"""Estimate matched-text timing growth with right-censored search windows."""
import math
from statistics import median

from sc1409_replay_io import read
from sc1527_prepare import LABELS, PLAN
from sc1527_runtime import OUT, checkpoint

INF = math.inf


def interval(run):
    if not run or not run["evaluable"]:
        return (0, INF)
    if run["first_certificate_seconds"] is not None:
        time = run["first_certificate_seconds"]
        return (time, time)
    if run["status"] == "CAPPED":
        return (run["timing"]["budget_seconds"], INF)
    return (0, INF)


def ratio(left, right):
    lo1, hi1 = left
    lo2, hi2 = right
    return (lo2 / hi1 if math.isfinite(hi1) and hi1 > 0 else 0,
            hi2 / lo1 if lo1 > 0 else INF)


def med_interval(values):
    return (median([x[0] for x in values]), median([x[1] for x in values]))


def finite(x):
    return x if math.isfinite(x) else None


def analyze():
    start = checkpoint("STAGE3_START", status="RUNNING")
    plan = read(PLAN)
    stages = [read(OUT / f"STAGE{i}.json") for i in (1, 2)]
    runs = stages[0]["runs"] | stages[1]["runs"]
    by_text = {label: {n: interval(runs.get(f"{n}_{label}")) for n in (29, 30, 31)} for label in LABELS}
    adjacent = {label: {f"{a}_{b}": ratio(obs[a], obs[b]) for a, b in ((29, 30), (30, 31))}
                for label, obs in by_text.items()}
    ratios = [x for item in adjacent.values() for x in item.values()]
    observed_ratios = [lo for lo, hi in ratios if lo == hi]
    calibrations = [row["29_30"][0] for row in adjacent.values()
                    if row["29_30"][0] == row["29_30"][1]]
    growth_interval = med_interval(ratios)
    growth = median(observed_ratios) if observed_ratios else None
    spread = (min(observed_ratios), max(observed_ratios)) if observed_ratios else None

    observed_31 = med_interval([obs[31] for obs in by_text.values()])
    prediction = {}
    for label, obs in by_text.items():
        lo, hi = obs[31]
        if math.isfinite(hi):
            prediction[label] = (lo, hi)
        elif len(calibrations) >= 2 and obs[30][0] == obs[30][1] and obs[30][0] * max(calibrations) > lo:
            time = obs[30][0]
            prediction[label] = (max(lo, time * min(calibrations)), time * max(calibrations))
        else:
            prediction[label] = (lo, INF)
    projected = med_interval(list(prediction.values()))
    supported = projected[1] < 6 * 3600
    from_stage1 = stages[0]["success"]
    request = from_stage1 or supported

    caps = plan["budgets_by_cards"]
    confirmed = [obs[31][0] for obs in by_text.values() if obs[31][0] == obs[31][1]]
    # Demand at least 2x the largest observed latency or sub-6h upper prediction,
    # keep at least twice the screening cap, and stop at the owner's 8h limit.
    if request:
        relevant = [2 * caps["31"], *(2*x for x in confirmed)]
        if math.isfinite(projected[1]):
            relevant.append(2 * projected[1])
        else:
            relevant.append(8 * 3600)
        case_budget = min(8 * 3600, math.ceil(max(relevant) / 60) * 60)
    else:
        case_budget = None

    # The 83-card calculation is a geometric scenario, 52 cards beyond this panel.
    # Report the spread and any right-censored upper endpoint explicitly.
    scenario83 = {}
    if growth and observed_31[0] > 0:
        lo, hi = spread
        base_lo, base_hi = observed_31
        scenario83 = dict(log10_seconds_at_31_lower_and_observed_median_factor=
                          math.log10(base_lo) + 52 * math.log10(growth),
                          log10_seconds_range=[math.log10(base_lo) + 52 * math.log10(lo),
                                              finite(math.log10(base_hi) + 52 * math.log10(hi))],
                          formula="T(83) = T(31) * factor**52")
    elif growth_interval[0] > 0 and observed_31[0] > 0:
        g_lo, g_hi = growth_interval
        lo, hi = observed_31
        scenario83 = dict(log10_seconds_range=[math.log10(lo) + 52 * math.log10(g_lo),
                                              finite(math.log10(hi) + 52 * math.log10(g_hi))],
                          formula="T(83) = T(31) * factor**52 using censor-compatible bounds")
    else:
        scenario83 = dict(identifiable=False, formula="T(83) = T(31) * factor**52")

    return checkpoint("SCALE", status="DECIDED", stage3_start=start,
                      measured_seconds={x: {str(n): list(map(finite, obs[n])) for n in (29, 30, 31)}
                                        for x, obs in by_text.items()},
                      adjacent_factor_intervals={x: {k: list(map(finite, v)) for k, v in ratios.items()}
                                                 for x, ratios in adjacent.items()},
                      paired_exact_ratios=observed_ratios, paired_exact_median=growth,
                      paired_exact_range=spread, adjacent_median_censor_interval=list(map(finite, growth_interval)),
                      calibration_29_to_30=calibrations,
                      observed_31_median_interval=list(map(finite, observed_31)),
                      per_text_31_sensitivity={x: list(map(finite, obs)) for x, obs in prediction.items()},
                      predicted_31_median_interval=list(map(finite, projected)),
                      supported_median_under_6h=supported, stage1_certificate=from_stage1,
                      request_eligible=request, long_seconds_per_case=case_budget,
                      scenario83=scenario83,
                      interpretation="A finite size-31 projection uses observed 31 times and the full spread of at least two measured 29-to-30 ratios. A projected interval contradicted by a 31-card censor stays unbounded. Keys and reader positions change across sizes, so the spread mixes both effects with deck size.")


if __name__ == "__main__":
    analyze()
