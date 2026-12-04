"""Equal-prior detection metrics and positive-slope development calibration."""

import math
from collections import defaultdict
from statistics import mean, pstdev


LOG2 = math.log(2)
RIDGE = 0.001


def softplus(value):
    return max(0.0, value) + math.log1p(math.exp(-abs(value)))


def probability(logit):
    if logit >= 0:
        return 1.0 / (1.0 + math.exp(-logit))
    exp_logit = math.exp(logit)
    return exp_logit / (1.0 + exp_logit)


def cllr(target, decoy):
    return (mean(softplus(-x) for x in target) + mean(map(softplus, decoy))) / (2 * LOG2)


def minimum_cllr(target, decoy):
    groups = defaultdict(lambda: [0, 0])
    for score in target:
        groups[score][0] += len(decoy)
    for score in decoy:
        groups[score][1] += len(target)

    blocks = []
    for score in sorted(groups):
        blocks.append(groups[score])
        while len(blocks) > 1:
            a, b = blocks[-2]
            c, d = blocks[-1]
            if a * d <= c * b:
                break
            blocks[-2:] = [[a + c, b + d]]

    loss = math.fsum(
        a * math.log2((a + b) / a) + b * math.log2((a + b) / b)
        for a, b in blocks if a and b
    )
    return loss / (2 * len(target) * len(decoy))


def bisect_zero(function, lower, upper):
    for _ in range(56):
        middle = (lower + upper) / 2
        if function(middle) < 0:
            lower = middle
        else:
            upper = middle
    return (lower + upper) / 2


def fit(target, decoy):
    assert len(target) == len(decoy)
    center = (mean(target) + mean(decoy)) / 2
    scale = pstdev(target + decoy) or 1.0
    x = [(score - center) / scale for score in target + decoy]
    n = len(x)
    sum_target = math.fsum(x[:len(target)])
    result = dict(center=center, scale=scale, intercept=0.0, slope=0.0)
    if sum_target <= 0 or mean(target) <= mean(decoy):
        return result

    def intercept(slope):
        linear = [slope * value for value in x]
        return bisect_zero(
            lambda a: math.fsum(probability(a + value) for value in linear) - n / 2,
            -max(linear), -min(linear),
        )

    def gradient(slope):
        a = intercept(slope)
        moment = math.fsum(value * probability(a + slope * value) for value in x)
        return (moment - sum_target) / n + RIDGE * slope

    upper = 1.0
    while gradient(upper) < 0:
        upper *= 2
    slope = bisect_zero(gradient, 0.0, upper)
    return dict(result, slope=slope, intercept=intercept(slope))


def logits(scores, model, method):
    centered = [score - model["center"] for score in scores]
    if method == "identity":
        return centered
    if method == "standardized":
        return [score / model["scale"] for score in centered]
    if method == "logistic":
        return [model["intercept"] + model["slope"] * (score / model["scale"]) for score in centered]
    raise ValueError(method)


def auc(target, decoy):
    return math.fsum((t > d) + 0.5 * (t == d) for t in target for d in decoy) / (len(target) * len(decoy))


def order_preserved(scores, mapped):
    ordered = sorted(zip(scores, mapped))
    return all(
        (a == b and x == y) or (a < b and x < y)
        for (a, x), (b, y) in zip(ordered, ordered[1:])
    )


def operating_point(target, decoy):
    return dict(
        target_positive=sum(logit >= 0 for logit in target),
        decoy_positive=sum(logit >= 0 for logit in decoy),
    )


def comparison(target, decoy, model):
    mins = minimum_cllr(target, decoy)
    result = dict(minimum=mins, auc=auc(target, decoy), gap=mean(t - d for t, d in zip(target, decoy)))
    for method in ("identity", "logistic"):
        t, d = logits(target, model, method), logits(decoy, model, method)
        value = cllr(t, d)
        result[method] = dict(cllr=value, excess=value - mins, **operating_point(t, d))
    result["gain"] = result["identity"]["cllr"] - result["logistic"]["cllr"]
    result["ordered"] = order_preserved(target + decoy, logits(target + decoy, model, "logistic"))
    result["wins"] = sum(t > d for t, d in zip(target, decoy))
    result["ties"] = sum(t == d for t, d in zip(target, decoy))
    result["losses"] = len(target) - result["wins"] - result["ties"]
    n = result["wins"] + result["losses"]
    result["sign_one_sided"] = sum(math.comb(n, k) for k in range(result["wins"], n + 1)) / 2**n
    return result


def quantiles(values, probabilities):
    values = sorted(values)
    return [values[int((len(values) - 1) * p)] for p in probabilities]
