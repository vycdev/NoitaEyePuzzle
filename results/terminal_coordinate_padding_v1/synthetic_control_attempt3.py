"""Attempt 3: test unknown shared filler over all five values."""
from itertools import permutations

PERMS = tuple(permutations(range(3)))


def unperm(token, perm):
    src = [0, 0, 0]
    for j, source_pos in enumerate(perm):
        src[source_pos] = token[j]
    return src


def encode(pair_digits, filler, perm):
    ds = list(pair_digits)
    ds.extend([filler] * ((-len(ds)) % 3))
    out = []
    for i in range(0, len(ds), 3):
        source = ds[i:i + 3]
        out.append(tuple(source[p] for p in perm))
    return out


def menu_passes(bodies, markers):
    passing = []
    for filler in range(5):
        for perm in PERMS:
            for include in (False, True):
                for direction in ("forward", "reverse"):
                    checks = []
                    for i, body in enumerate(bodies):
                        if (len(body) + int(include)) % 2 == 0:
                            continue
                        tokens = ([markers[i]] if include else []) + body
                        digits = [d for tok in tokens for d in unperm(tok, perm)]
                        if direction == "reverse":
                            digits.reverse()
                        checks.append(digits[-1] == filler)
                    if checks and all(checks):
                        passing.append({"filler": filler, "perm": list(perm),
                                        "include_marker_count": include,
                                        "direction": direction})
    return passing


def run():
    units, seeds = (1, 2, 4, 5, 7, 8), (0, 1, 2, 3, 4, 0)
    planted_perm, planted_filler = PERMS[4], 4
    positives = [encode([(seed + j) % 5 for j in range(2 * m)], planted_filler, planted_perm)
                 for m, seed in zip(units, seeds)]
    markers = [(i % 5,) * 3 for i in range(len(units))]
    positive_survivors = menu_passes(positives, markers)
    if not any(x["filler"] == planted_filler and x["perm"] == list(planted_perm)
               and not x["include_marker_count"] and x["direction"] == "forward"
               for x in positive_survivors):
        raise RuntimeError("planted positive setting was not recovered")
    # Negative: each body uses a different filler. Both possible odd-body subsets
    # have distinct fillers, and synthetic markers use distinct per-body values.
    varied_fillers = [0, 1, 2, 3, 4, 0]
    negatives = [encode([(seed + j) % 5 for j in range(2 * m)], varied_fillers[i], planted_perm)
                 for i, (m, seed) in enumerate(zip(units, seeds))]
    negative_survivors = menu_passes(negatives, markers)
    if negative_survivors:
        raise RuntimeError("per-body filler negative left a shared-filler survivor")
    print({"positive_counts": [len(b) for b in positives],
           "positive_survivor_count": len(positive_survivors),
           "planted_setting_recovered": True,
           "negative_per_body_fillers": varied_fillers,
           "negative_survivors": negative_survivors,
           "settings_tested_per_fixture": 5 * len(PERMS) * 2 * 2})


if __name__ == "__main__":
    run()
