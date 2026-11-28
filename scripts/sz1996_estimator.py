"""Predict a Separator size set from three practice-calibrated glyph counts."""

from math import ceil

import numpy as np

DEV_SIZES = (4, 8, 12, 16, 20, 24, 28, 32)
SIZES = np.arange(2, 36)
FEATURES = 3


def decreasing(values, weights):
    """Weighted least-squares projection onto a nonincreasing sequence."""
    blocks = []
    for i, (value, weight) in enumerate(zip(values, weights, strict=True)):
        blocks.append((i, i + 1, value * weight, weight))
        while len(blocks) >= 2:
            lo, mid, a, n = blocks[-2]
            _, hi, b, k = blocks[-1]
            if a / n >= b / k:
                break
            blocks[-2:] = [(lo, hi, a + b, n + k)]
    return np.array([total / count for lo, hi, total, count in blocks for _ in range(lo, hi)])


def interpolate(values, *, extrapolate=False):
    values = np.asarray(values)
    # Extend the nearest segment to sizes 2–3 and 33–35 for expected counts only.
    result = np.interp(SIZES, DEV_SIZES, values)
    if extrapolate:
        left = SIZES < DEV_SIZES[0]
        right = SIZES > DEV_SIZES[-1]
        result[left] = values[0] + (SIZES[left] - DEV_SIZES[0]) * (values[1] - values[0]) / 4
        result[right] = values[-1] + (SIZES[right] - DEV_SIZES[-1]) * (values[-1] - values[-2]) / 4
        result = np.maximum(result, 0)
    return result


def parameters(groups):
    means = np.array([group.mean(axis=0) for group in groups])
    counts = [len(group) for group in groups]
    monotone = [decreasing(means[:, k], counts) for k in range(FEATURES)]
    means = np.column_stack([interpolate(values, extrapolate=True) for values in monotone])
    covariances = np.array([np.cov(group, rowvar=False) for group in groups])
    pooled = np.average(covariances, weights=np.asarray(counts) - 1, axis=0)
    covariances = 0.5 * covariances + 0.5 * pooled + np.eye(FEATURES)
    covariances = np.array([
        [interpolate(covariances[:, i, j]) for j in range(FEATURES)]
        for i in range(FEATURES)
    ]).transpose(2, 0, 1)
    return means, covariances


def scores(features, means, covariances):
    deltas = features - means
    inverse = np.linalg.inv(covariances)
    squared = np.einsum("mi,mij,mj->m", deltas, inverse, deltas)
    sign, logdet = np.linalg.slogdet(covariances)
    assert np.all(sign == 1)
    deviance = squared + logdet
    return squared, deviance


def upper_rank(values, rate):
    return float(sorted(values)[min(len(values), ceil(rate * (len(values) + 1))) - 1])


def fit(rows):
    groups = [np.array([row["features"] for row in rows if row["m"] == m]) for m in DEV_SIZES]
    assert all(group.shape == (40, FEATURES) for group in groups)
    ratios, distances = [], []
    for group_index, (size, group) in enumerate(zip(DEV_SIZES, groups, strict=True)):
        heldout_ratios = []
        for index, observation in enumerate(group):
            others = groups.copy()
            others[group_index] = np.delete(group, index, axis=0)
            squared, deviance = scores(observation, *parameters(others))
            distances.append(float(squared.min()))
            heldout_ratios.append(float(deviance[size - 2] - deviance.min()))
        ratios.append(heldout_ratios)
    means, covariance = parameters(groups)
    thresholds = [upper_rank(values, .90) for values in ratios]
    return dict(means=means.tolist(), covariance=covariance.tolist(),
                threshold=interpolate(thresholds).tolist(), typicality=upper_rank(distances, .95),
                dev_thresholds=thresholds, dev_sizes=list(DEV_SIZES))


class Estimator:
    def __init__(self, frozen):
        self.means = np.array(frozen["means"])
        self.covariance = np.array(frozen["covariance"])
        self.threshold = np.array(frozen["threshold"])
        self.typicality = frozen["typicality"]

    def estimate(self, features):
        squared, deviance = scores(np.asarray(features), self.means, self.covariance)
        relative = deviance - deviance.min()
        guard = float(squared.min()) > self.typicality
        keep = SIZES if guard else SIZES[relative <= self.threshold]
        assert len(keep) > 0
        order = sorted(keep.tolist(), key=lambda m: (deviance[m - 2], m))
        return dict(size_set=keep.tolist(), size_order=order, width=len(keep), typicality_guard=guard,
                    best_distance=round(float(squared.min()), 8))

    def explain(self, features, estimate, names):
        """Describe the marginal deviance contrasts for the nearest excluded size."""
        excluded = sorted(set(SIZES.tolist()) - set(estimate["size_set"]))
        if not excluded:
            return dict(nearest_excluded_size=None, largest_marginal_contrast=None)
        best = estimate["size_order"][0]
        _, deviance = scores(np.asarray(features), self.means, self.covariance)
        alternative = min(excluded, key=lambda m: (deviance[m - 2], m))
        variance = np.diagonal(self.covariance, axis1=1, axis2=2)
        marginal = (features - self.means) ** 2 / variance + np.log(variance)
        contrast = dict(zip(names, map(float, marginal[alternative - 2] - marginal[best - 2]), strict=True))
        return dict(nearest_excluded_size=alternative, marginal_deviance_contrasts=contrast,
                    largest_marginal_contrast=max(contrast, key=contrast.get))
