"""A frozen ciphertext-only return score, with no named reader map."""

from math import sqrt

import numpy as np

SHORT = slice(2, 13)
ALPHA = 0.05


def components(counts, opportunities):
    """The step 1799 B4 constant-rate residuals and Pearson dispersion."""
    counts = np.asarray(counts, dtype=float)
    weights = np.asarray(opportunities, dtype=float)
    expected = counts.sum(axis=-1, keepdims=True) * (weights / weights.sum())
    if not np.all(expected > 0):
        raise ValueError("Return profile has an empty null expectation")
    residual = (counts - expected) / np.sqrt(expected)
    dispersion = (residual ** 2).sum(axis=-1)
    return residual, dispersion


def direction(training_by_language, opportunities):
    """Pool the short-gap signature with equal weight per language."""
    short = [components(counts, opportunities)[0][:, SHORT].mean(axis=0)
             for counts in training_by_language]
    vector = np.mean(short, axis=0)
    norm = np.linalg.norm(vector)
    return (vector / norm).tolist() if norm > 0 else vector.tolist()


def score(counts, opportunities, signature):
    residual, dispersion = components(counts, opportunities)
    # The signature is in standardised residual units. The full Pearson term
    # contributes at one fourth of its nominal 82-df null standard deviation.
    return residual[..., SHORT] @ np.asarray(signature) + (dispersion - 82) / (4 * sqrt(164))


def placement(value, controls):
    controls = np.asarray(controls)
    n = len(controls) + 1
    low = int(np.count_nonzero(controls <= value))
    high = int(np.count_nonzero(controls >= value))
    lower, upper = (1 + low) / n, (1 + high) / n
    minimum, maximum = float(controls.min()), float(controls.max())
    return dict(lower_p=lower, upper_p=upper, two_sided_p=min(1.0, 2 * min(lower, upper)),
                lower_count=low, upper_count=high, control_count=n - 1,
                minimum=minimum, maximum=maximum, inside=minimum <= value <= maximum)
