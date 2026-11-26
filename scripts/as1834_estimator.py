"""Frozen size likelihoods and group-conditional compatibility ranks."""

from math import log
import os

# Apply before loading NumPy, including in independent replays.
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
             "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"
import numpy as np

from as1834_model import DEPTHS, SIZES

VARIANTS = ("all", "returns")
RIDGE = 0.65
ALPHA = 0.10
POOLED_DEPTHS = (5, 10, 15, 20, 25, 30)


def vectors(features):
    pooled = [features["pooled"][d - 1] for d in POOLED_DEPTHS]
    local = np.array([[curve[d - 1] for d in DEPTHS] for curve in features["local"]])
    returns = np.asarray(features["returns"], dtype=float)
    return {"all": np.concatenate((pooled, local.mean(axis=0), local.std(axis=0), returns)),
            "returns": returns}


def log_sum_exp(values, axis):
    high = values.max(axis=axis, keepdims=True)
    return (high + np.log(np.exp(values - high).sum(axis=axis, keepdims=True))).squeeze(axis)


class SizeLikelihood:
    def __init__(self, fit, calibration):
        self.groups = tuple(sorted(fit))
        assert self.groups == tuple(sorted(calibration))
        groups = [np.asarray(fit[group], dtype=float) for group in self.groups]
        self.means = np.array([matrix.mean(axis=0) for matrix in groups])
        within = np.concatenate([matrix - center for matrix, center in
                                 zip(groups, self.means, strict=True)])
        cov = within.T @ within / (len(within) - len(groups))
        self.scale = np.sqrt(np.maximum(np.diag(cov), 1e-9))
        self.means /= self.scale
        corr = cov / np.outer(self.scale, self.scale)
        self.precision = np.linalg.inv((1 - RIDGE) * corr + RIDGE * np.eye(len(self.scale)))
        self.by_size = tuple(np.flatnonzero([group[0] == size for group in self.groups])
                             for size in SIZES)
        self.calibration = {}
        for size, groups_at_size in zip(SIZES, self.by_size, strict=True):
            by_group = []
            for j in groups_at_size:
                scores = self.losses(calibration[self.groups[j]])
                by_group.append(np.sort(scores[:, SIZES.index(size)]))
            self.calibration[size] = by_group

    def logits(self, rows):
        delta = np.array(rows, dtype=float)[:, None, :] / self.scale - self.means
        components = -0.5 * np.sum((delta @ self.precision) * delta, axis=-1)
        return np.column_stack([log_sum_exp(components[:, group], 1) - log(len(group))
                                for group in self.by_size])

    def losses(self, rows):
        scores = self.logits(rows)
        return scores.max(axis=1, keepdims=True) - scores

    def predict(self, vector):
        scores = self.logits([vector])[0]
        estimate = SIZES[int(scores.argmax())]
        loss = scores.max() - scores
        probabilities = {}
        for size, target_loss in zip(SIZES, loss, strict=True):
            probabilities[size] = float(max(
                (1 + len(reference) - np.searchsorted(reference, target_loss, side="left"))
                / (1 + len(reference)) for reference in self.calibration[size]))
        return dict(estimate=estimate,
                    compatible=[size for size, pval in probabilities.items() if pval > ALPHA],
                    pvalues=probabilities)


def self_check():
    """Known separation and exact conformal rank arithmetic on artificial features."""
    fit, cal = {}, {}
    for size in SIZES:
        for row in (0, 1):
            cell = (size, "en", "artificial", row)
            fit[cell] = [[size + delta, 2 + row] for delta in (-0.1, 0.0, 0.1)]
            cal[cell] = [[size, 2 + row]] * 19
    lm = SizeLikelihood(fit, cal)
    for size in SIZES:
        expected = dict.fromkeys(SIZES, 0.05)
        expected[size] = 1.0
        assert lm.predict([size, 2]) == dict(estimate=size, compatible=[size], pvalues=expected)
    return len(SIZES)
