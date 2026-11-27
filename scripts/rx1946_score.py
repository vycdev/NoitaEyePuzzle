"""Jeffreys-smoothed Noita deck predictive scores and held-out calibration."""

import numpy as np

from rx1946_panels import FAMILY, QS

BASELINES = ("L1249", "W4")
SEPARATORS = ("Separator16", "Separator32")
PROFILE_WIDTHS = (4, 8, 8, 16)
EVENT_LIMIT = 32
GROUPS = {"R": (0, 1), "O": (2, 3), "L": (4,), "profile": (5, 6, 7, 8)}


def q_slots(n):
    i = np.arange(n)
    return (i // 4 + i % 4) % len(QS)


def feature_bins(values):
    values = np.asarray(values, dtype=np.int64)
    return np.concatenate((np.minimum(values[..., :5], EVENT_LIMIT),
                           values[..., 5:] // PROFILE_WIDTHS), axis=-1)


def support(opportunities):
    return np.array([EVENT_LIMIT + 1] * 5 + [
        n // w + 1 for n, w in zip(opportunities, PROFILE_WIDTHS, strict=True)])


def penalties(laws):
    return np.log2([len(QS) * sum(FAMILY[other] == FAMILY[law] for other in laws)
                    for law in laws])


def fit(totals, sizes):
    bins = feature_bins(totals)
    slots = q_slots(len(bins))
    table = np.full((bins.shape[1], len(QS), len(sizes), max(sizes)), -np.inf)
    for q in range(len(QS)):
        stratum = bins[slots == q]
        for law in range(bins.shape[1]):
            for k, capacity in enumerate(sizes):
                tally = np.bincount(stratum[:, law, k], minlength=capacity)
                assert len(tally) == capacity
                table[law, q, k, :capacity] = np.log2(
                    (tally + 0.5) / (len(stratum) + 0.5 * capacity))
    return table


def components(model, wanted):
    bins = feature_bins(np.asarray(wanted, dtype=int))
    return np.stack([model[:, :, k, bins[..., k]] for k in range(bins.shape[-1])], axis=-1)


def config_scores(model, wanted, laws):
    scores = components(model, wanted).sum(axis=-1)
    reshape = (-1,) + (1,) * (scores.ndim - 1)
    return scores - penalties(laws).reshape(reshape)


def rank_scores(model, populations, laws):
    scores = config_scores(model, populations, laws).max(axis=1)

    def law(name):
        return scores[laws.index(name)]

    return law("Separator16") - np.maximum(law("L1249"), law("W4"))


def deck_ranks(model, populations, laws):
    return {law: rank_scores(model, populations[:, k], laws) for k, law in enumerate(laws)}


def cutoff(ranks):
    return float(max(np.quantile(ranks[name], .90, method="inverted_cdf") for name in BASELINES))


def auc(positive, negative):
    differences = positive[:, None] - negative[None, :]
    return float(np.mean((differences > 0) + 0.5 * (differences == 0)))


def frequencies(ranks, threshold, *, inclusive=False):
    return {law: dict(flags=int(np.count_nonzero(values >= threshold if inclusive else
                                                values > threshold)), n=len(values))
            for law, values in ranks.items()}


def bootstrap(totals, wanted, sizes, laws, seed, draws=600, blocks=128):
    # All laws on a given row share text and reader-bank seeds. Resample
    # matched rows as 128 balanced blocks, preserving source/q allocation.
    assert len(totals) % (12 * blocks) == 0
    packed = totals.reshape(blocks, len(totals) // blocks, len(laws), len(sizes))
    slots = q_slots(packed.shape[1])
    hits = feature_bins(packed) == feature_bins(wanted)
    sums = np.stack([hits[:, slots == q].sum(axis=1) for q in range(len(QS))], axis=2)
    weights = np.random.default_rng(seed).multinomial(blocks, [1 / blocks] * blocks, size=draws)
    counts = np.einsum("db,blqf->dlqf", weights, sums)
    mass = (counts + .5) / (len(totals) / len(QS) + .5 * sizes)
    return np.log2(mass).sum(axis=-1).max(axis=-1) - penalties(laws)


def predictive_bands(totals, law_index, chosen_q):
    scores = totals[:, law_index, 5:]
    rows = scores[q_slots(len(scores)) == chosen_q]
    return np.quantile(rows, [.025, .975], axis=0, method="inverted_cdf").astype(int).T.tolist()


def tests():
    rows = np.zeros((12, 6, 9), dtype=np.uint64)
    rows[:, 0, 0] = 1
    from rx1946_panels import LAWS
    capacities = support([100] * 4)
    model = fit(rows, capacities)
    assert components(model, rows[0, 0]).shape == (6, 3, 9)
    assert np.isclose(model[0, 0, 0, 1] - model[0, 0, 0, 0], np.log2(9))
    ranked = deck_ranks(model, rows, LAWS)
    assert auc(ranked["Separator16"], ranked["L1249"]) == 1
    assert frequencies(ranked, cutoff(ranked))["W4"]["flags"] == 0
    assert auc(np.zeros(3), np.zeros(4)) == .5
    assert bootstrap(rows, rows[0, 0], capacities, LAWS, 1946, draws=4, blocks=1).shape == (4, 6)
    return ["exact Jeffreys counts from unsigned deck totals", "held-out rank and cutoff mechanics", "tied ranks",
            "balanced paired bootstrap shape"]
