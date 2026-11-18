"""Readability tests for the text selected by the frozen R0 puzzle rule."""
from functools import lru_cache

from gd1404_clock import ROOT
import numpy as np

ALPHABET = 27
CANDIDATES = ("four_gram", "worst_message", "repair_burden")
PARAMETERS = {"four_gram": 2, "worst_message": 2, "repair_burden": 3}
REPAIR_PRIOR = 0.02


@lru_cache(maxsize=4)
def table(language, order):
    stem = {4: "lm", 5: "S"}[order]
    return np.memmap(ROOT / f"generated/rb1388/{stem}_{language}.bin", dtype="<f8", mode="r")


def gram_indices(line, order):
    codes = []
    code = 0
    for i, value in enumerate(line):
        code = (code * ALPHABET + int(value)) % ALPHABET**order
        start = sum(ALPHABET**j for j in range(1, min(order, i + 1)))
        codes.append(start + code)
    return np.asarray(codes, dtype=np.int64)


def repair_evidence(line, hidden, language):
    """Expected single-site corruption count under a uniform substitution channel."""
    model = table(language, 5)
    codes = gram_indices(line, 5)
    positions = np.flatnonzero(hidden)
    if not len(positions):
        return 0.0

    alternatives = np.arange(ALPHABET) - line[positions, None]
    delta = np.zeros(alternatives.shape, dtype=np.float64)
    # A single letter changes each term ending from this column to four ahead.
    for following in range(5):
        present = positions + following < len(line)
        targets = positions[present] + following
        perturbation = alternatives[present] * ALPHABET**following
        observed = codes[targets, None]
        delta[present] += model[observed + perturbation] - model[observed]

    # The unchanged letter is absent from the substitution alternative.
    ratio = (np.exp(delta).sum(axis=1) - 1.0) / (ALPHABET - 1)
    posterior = ratio / (ratio + (1 - REPAIR_PRIOR) / REPAIR_PRIOR)
    return float(posterior.sum())


def features(text, known, language, active=CANDIDATES):
    """Return quality scores. Higher is better for each guard."""
    model = table(language, 4)
    sum4 = 0.0
    count = 0
    means = []
    repair = 0.0
    offset = 0
    for crib in known:
        line = text[offset:offset + len(crib)].astype(np.int64)
        offset += len(crib)
        hidden = ~np.asarray(crib, dtype=bool)
        if hidden.any():
            values = model[gram_indices(line, 4)[hidden]]
            mean = float(values.mean())
            sum4 += float(values.sum())
            count += len(values)
            means.append(mean)
            if "repair_burden" in active:
                repair += repair_evidence(line, hidden, language)
    assert offset == len(text) == 1027
    return {"four_gram": sum4 / count if count else 0.0,
            "worst_message": min(means, default=0.0), "repair_burden": -repair}


def allows(name, cutoffs, quality, language, known):
    # A fully supplied verified text has no unscored letters to assess.
    return all(all(message) for message in known) or quality[name] >= cutoffs[language]
