"""Choose a whole, verified synthetic puzzle text from two search pools."""
from collections import Counter

import pf1474_select as c1
from lb1394_common import FLOOR

CANDIDATES = ("shared", "close-leaders", "consensus")
TOP = 20
CLOSE = 10


def distance(a, b):
    return sum(x != y for x, y in zip(a, b, strict=True))


def merge(template, arms):
    rows = {}
    for arm in arms:
        for row in arm:
            if row["flat"] not in rows:
                rows[row["flat"]] = dict(row, rank=len(rows) + 1)
    return template.subset(list(rows.values()))


def consensus(rows):
    columns = [Counter(col).most_common(1)[0] for col in zip(*(row["flat"] for row in rows))]
    return tuple((position, symbol) for position, (symbol, count) in enumerate(columns)
                 if 2 * count > len(rows))


def first_choice(template, arms):
    union = merge(template, arms)
    return c1.choose_c1(union, c1.ranked(union))


def choose(candidate, arms, primary):
    """Preserve C1; every fallback returns one of the supplied witnesses."""
    pick, rule = primary
    if pick:
        return pick, rule
    if not all(arms):
        return None, "abstain"
    left, right = (sorted(rows, key=lambda row: (-row["S"], row["rank"]))[:TOP] for rows in arms)
    if candidate == "shared":
        right_texts = {row["flat"] for row in right}
        eligible = [row for row in left if row["flat"] in right_texts]
    elif candidate == "close-leaders":
        leaders = (left[0], right[0])
        eligible = leaders if distance(leaders[0]["flat"], leaders[1]["flat"]) <= CLOSE else ()
    elif candidate == "consensus":
        if min(len(left), len(right)) < 2:
            return None, "abstain"
        votes = (consensus(left), consensus(right))
        length = len(left[0]["flat"])
        if min(map(len, votes)) < length - CLOSE:
            return None, "abstain"
        eligible = [row for row in (*left, *right) if all(
            sum(row["flat"][i] != symbol for i, symbol in view) <= CLOSE for view in votes)]
    else:
        raise ValueError(candidate)
    best = min((row for row in eligible if row["old4"] >= FLOOR),
               key=lambda row: (-row["S"], row["flat"]), default=None)
    return (best, candidate) if best is not None else (None, "abstain")
