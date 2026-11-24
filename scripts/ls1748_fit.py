"""Fit affine ladder descriptions with interval and censoring sensitivity."""
from math import comb, lgamma, log, log2

import ls1748_data as ls

TARGET_CARDS = 83
GRID_SLACK = 50
SEALED_43 = dict(cards=43, lo=0, hi=720, cohort="sealed", label="1733-3-of-4")
HISTORICAL = [
    dict(cards=43, lo=601, hi=720, cohort="opened", label="1726-en"),
    dict(cards=43, lo=0, hi=600, cohort="opened", label="1726-fi"),
]


def bits_per_message(n):
    sites = set(ls.readers(n))
    full = 1 + 2*comb(n, 3) + 3*comb(n, 4)
    off_diagonal = n-2 + comb(n-2, 2)
    holes = n-len(sites)
    # Every off-diagonal push of a particular position occurs equally often.
    # A reader-predecessor must be sent to a hole, whereas a hole-predecessor
    # can also stay put. Row zero is fixed. The named reset is any permutation.
    row_counts = [holes*off_diagonal if x-1 in sites else full-len(sites)*off_diagonal
                  for x in sorted(sites - {0})]
    return (lgamma(n+1)/log(2)+sum(map(log2, row_counts))) / len(ls.LENGTHS)


def observations(stage2):
    data = list(HISTORICAL)
    for cards, panel in stage2.get("decks", {}).items():
        for language, entry in panel["plants"].items():
            first = entry.get("first_read")
            rungs = sorted(map(int, entry["runs"]))
            if first is not None:
                lower = max((r+1 for r in rungs if r < first), default=0)
                upper = first
            elif len(rungs) == len(ls.RUNGS):
                lower, upper = rungs[-1]+1, None
            else:
                continue
            data.append(dict(cards=int(cards), lo=lower, hi=upper, cohort="opened",
                             label=f"1748-{cards}-{language}"))
    return data


def fit(data, x_of):
    import numpy as np
    from scipy.optimize import linprog, minimize

    x = np.array([x_of(r["cards"]) for r in data], dtype=float)
    if len(set(x)) < 2:
        return dict(status="UNIDENTIFIED", reason="Only one observed fitted deck size")
    center = float(x.mean())
    x -= center
    matrix = np.column_stack((np.ones(len(x)), x))
    targets = [(r["hi"]+r["lo"])/2 if r["hi"] is not None else r["lo"] for r in data]
    init = np.linalg.lstsq(matrix, targets, rcond=None)[0]
    lower = np.array([r["lo"] for r in data], dtype=float)
    upper = np.array([r["hi"] if r["hi"] is not None else np.inf for r in data], dtype=float)

    def loss(theta):
        predicted = matrix @ theta
        misses = np.maximum(lower-predicted, 0) + np.maximum(predicted-upper, 0)
        # A weak midpoint preference only breaks ambiguity among compatible fits.
        return float((misses**2).sum() + 1e-5*((predicted-targets)**2).sum())

    point = minimize(loss, init, method="Powell", options=dict(xtol=1e-8, ftol=1e-10))
    assert point.success, point.message
    constraints, limits = [], []
    for row, lo, hi in zip(matrix, lower, upper, strict=True):
        constraints.append([-row[0], -row[1], -1])
        limits.append(-lo)
        if np.isfinite(hi):
            constraints.append([row[0], row[1], -1])
            limits.append(hi)
    bounds = [(None, None), (None, None), (0, None)]
    margin = linprog([0, 0, 1], A_ub=constraints, b_ub=limits, bounds=bounds, method="highs", options={"threads": 1})
    assert margin.success, margin.message
    tolerance = margin.fun + GRID_SLACK
    target_x = float(x_of(TARGET_CARDS) - center)
    extremes = []
    for direction in (1, -1):
        result = linprog([direction, direction*target_x, 0], A_ub=constraints, b_ub=limits,
                         bounds=[*bounds[:2], (0, tolerance)], method="highs", options={"threads": 1})
        assert result.success or result.status == 3, result.message
        extremes.append(float(direction*result.fun) if result.success else None)
    return dict(status="FIT", x_center=center, intercept_at_center=float(point.x[0]),
                slope=float(point.x[1]), predicted_83=float(point.x @ [1, target_x]),
                sensitivity_83=extremes, minimum_interval_violation=float(margin.fun),
                allowed_interval_violation=float(tolerance),
                fitted_observations=[float(y) for y in matrix @ point.x])


def report(stage2):
    observations_open = observations(stage2)
    sources = dict(strict_opened=observations_open, with_sealed_anchor=[*observations_open, SEALED_43])
    decline = {}
    for n, panel in stage2.get("decks", {}).items():
        misses = [(lang, k, result) for lang, r in panel["plants"].items()
                  for k, result in r["runs"].items()
                  if not (result["grade"] and result["grade"]["qualifying"])]
        decline[n] = dict(misses=len(misses),
                          reset_wrong=sum(bool(result["findings"].get("wrong_reset_names"))
                                          for _, _, result in misses),
                          rows_absent_from_all=sum(bool(result["findings"].get("absent_all_start_rows"))
                                                   for _, _, result in misses),
                          cap=sum(bool(result["caps"]) for _, _, result in misses))
    fits = {label: {metric: fit(data, coordinate)
                    for metric, coordinate in (("deck_size", float), ("key_bits", bits_per_message))}
            for label, data in sources.items()}
    strict_range = [model.get("sensitivity_83") for model in fits["strict_opened"].values()]
    bounded = all(row is not None and all(x is not None for x in row) for row in strict_range)
    observed_range = [min(row[0] for row in strict_range), max(row[1] for row in strict_range)] if bounded else None
    decision = "FITTED_RANGE_ABOVE_ZERO" if bounded and observed_range[0] > 100 else "ZERO_PATH_NOT_DEMONSTRATED"
    eligible = []
    for n, panel in stage2.get("decks", {}).items():
        if (set(panel["plants"]) == {"en", "fi"}
                and all(row.get("first_read") == 0 for row in panel["plants"].values())
                and (panel["shuffle"] or {}).get("status") == "PROVED_KEYLESS"):
            eligible.append(int(n))
    if eligible:
        decision = "FREEZE_ZERO_LETTER_PANEL"
    return dict(status="COMPLETE", observations=sources, fits=fits, sensitivity_83_union=observed_range,
                sensitivity_rule="Smallest interval violation plus 50 supplied letters. "
                                 "Bounds are descriptive and may exceed the 0–1027 domain.",
                scope="Same 1726/1733 panel line. 37 M/P8, 57 v3/v6 and 83 v4 differ in "
                      "solver or schedule and are excluded. 83 panel-lineage opened 960 remains a "
                      "historical check, with a larger budget and a port, outside the fitted points.",
                miss_indicators=decline, decision=decision, eligible_zero_letter_sizes=eligible,
                historical_83=dict(opened_panel_port=960, opened_v4=840, sealed_v4=900))


if __name__ == "__main__":
    ls.setup()
    end = ls.stage(3, 1200)
    result = report(ls.read(ls.OUT / "STAGE2.json"))
    assert ls.awake() < end
    ls.record("STAGE3", **result)
