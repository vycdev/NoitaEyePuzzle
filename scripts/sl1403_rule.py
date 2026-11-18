"""Frozen selection functions over verified Noita puzzle certificates."""
from sl1403_common import FLOOR, applyrule, np

PARAMETERS = {"R0": 2, "R2R0": 4, "R2R0_TOP": 4, "R2R0_TOP_WIDE": 6}


def medoid(texts, ranked):
    subset = texts[ranked[:20]]
    consensus = np.empty(subset.shape[1], dtype=np.uint8)
    for i, column in enumerate(subset.T):
        counts = np.bincount(column, minlength=27)
        consensus[i] = next(x for x in column if counts[x] == counts.max())
    nearest = int(np.argmin(np.count_nonzero(subset != consensus, axis=1)))
    spread = int(np.count_nonzero(subset != subset[nearest], axis=1).max())
    return int(ranked[nearest]), spread


def select(rule, texts, order5, order4):
    """Return a pool index. Equal scores preserve the verified pool order."""
    r0 = applyrule("R0", texts, order5, order4)
    if rule == "R0" or not len(order5):
        return r0
    r2 = applyrule("R2", texts, order5, order4)
    if rule == "R2":
        return r2
    if rule == "R2R0":
        return r2 if r2 is not None else r0
    if rule not in ("R2R0_TOP", "R2R0_TOP_WIDE"):
        raise ValueError(rule)
    if r0 is not None:
        return r0
    ranked = np.argsort(-order5, kind="stable")
    top = int(ranked[0])
    if r2 is not None:
        return top if order4[top] >= FLOOR else r2
    if rule == "R2R0_TOP_WIDE":
        nearest, spread = medoid(texts, ranked)
        if order4[nearest] >= FLOOR and order4[top] >= FLOOR + .10 and spread <= .03 * texts.shape[1]:
            return top
    return None
