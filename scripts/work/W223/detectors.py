"""Primary within-body detector scores and the frozen calling rule."""

import math
from collections import Counter, defaultdict
from fractions import Fraction

PERIODS = tuple(range(2, 81))
LAGS = tuple(range(1, 101))
METHODS = ("lag", "gaps", "spectrum")
EPSILON = 1e-12

SPECTRAL_BASIS = {
    period: (
        tuple(math.cos(math.tau * lag / period) for lag in LAGS),
        tuple(math.sin(math.tau * lag / period) for lag in LAGS),
    )
    for period in PERIODS
}


def lag_counts(packet):
    equal, exposure = [], []
    for lag in LAGS:
        exposure.append(sum(max(0, len(body) - lag) for body in packet))
        equal.append(sum(sum(left == right for left, right in zip(body, body[lag:]))
                         for body in packet if len(body) > lag))
    return equal, exposure


def gap_histogram(packet):
    histogram = [0] * (len(LAGS) + 1)
    for body in packet:
        earlier = defaultdict(list)
        for start in range(len(body) - 2):
            trigram = tuple(body[start:start + 3])
            for other in earlier[trigram]:
                gap = start - other
                if gap <= LAGS[-1]:
                    histogram[gap] += 1
            earlier[trigram].append(start)
    return histogram


def recurrence_amplitudes(fractions):
    mean = math.fsum(fractions) / len(fractions)
    residuals = [value - mean for value in fractions]
    return [
        math.hypot(
            math.fsum(value * coefficient for value, coefficient in zip(residuals, cosine)),
            math.fsum(value * coefficient for value, coefficient in zip(residuals, sine)),
        ) / len(residuals)
        for cosine, sine in SPECTRAL_BASIS.values()
    ]


def score(packet):
    equal, exposure = lag_counts(packet)
    gaps = gap_histogram(packet)
    fractions = [Fraction(hits, pairs) for hits, pairs in zip(equal, exposure)]
    return {
        "lag": [fractions[period - 1] for period in PERIODS],
        "gaps": [sum(gaps[period::period]) for period in PERIODS],
        "spectrum": recurrence_amplitudes([float(value) for value in fractions]),
    }


def peak(method, scores):
    best = max(scores)
    contenders = [
        period for period, value in zip(PERIODS, scores)
        if (best - value <= EPSILON if method == "spectrum" else best == value)
    ]
    return best, contenders


def inclusive_rank(method, best, reference):
    tolerance = EPSILON if method == "spectrum" else 0
    return 1 + sum(value >= best - tolerance for value in reference)


def encode_score(value):
    return [value.numerator, value.denominator] if isinstance(value, Fraction) else value


def select(scores, reference):
    calls = {}
    for method, values in scores.items():
        best, contenders = peak(method, values)
        rank = inclusive_rank(method, best, reference[method])
        flag = rank <= 20
        decision = "tie" if len(contenders) > 1 else "call" if flag else "weak"
        calls[method] = {
            "score": encode_score(best),
            "peaks": contenders,
            "rank": rank,
            "decision": decision,
            "call": contenders[0] if decision == "call" else None,
        }
    return calls


def call_kind(period, call, copy_lag):
    if not period:
        return "false_copy_lag" if call == copy_lag else "false_other"
    if call == period:
        return "exact_and_copy_lag" if call == copy_lag else "exact"
    if call % period == 0:
        return "multiple_and_copy_lag" if call == copy_lag else "multiple"
    if call == copy_lag:
        return "copy_lag"
    return "divisor" if period % call == 0 else "other"


def summarize(rows, methods=METHODS):
    arms = {}
    rescue = {method: Counter() for method in methods if method != "lag"}
    for case in rows:
        period, arm = case["period"], case["arm"]
        counts = arms.setdefault(f"{period}/{arm}", {method: Counter() for method in methods})
        copy_lag = case["copy_lag"] if arm == "copy" else None
        for method in methods:
            result = case["outputs"][method]
            if result["call"] is None:
                status = result["decision"]
                if status == "tie" and result["rank"] <= 20:
                    status = "significant_tie"
            else:
                status = call_kind(period, result["call"], copy_lag)
            counts[method][status] += 1

        if not period:
            continue
        lag = case["outputs"]["lag"]
        if len(lag["peaks"]) != 1 or lag["peaks"][0] == period:
            continue
        selected = lag["peaks"][0]
        if selected % period and selected != copy_lag:
            continue
        for method, tally in rescue.items():
            tally["raw_lag_aliases"] += 1
            tally["raw_lag_aliases_rescued"] += case["outputs"][method]["call"] == period
            if lag["call"] is not None:
                tally["significant_lag_aliases"] += 1
                tally["significant_lag_aliases_rescued"] += case["outputs"][method]["call"] == period
    return {"arms": arms, "rescue": rescue}
