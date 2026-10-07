"""Attempt 2: fixed-filler terminal padding signature controls."""
from itertools import permutations

PERMS = tuple(permutations(range(3)))


def pack(digits):
    if len(digits) % 3:
        raise ValueError("complete triples required")
    return [tuple(digits[i:i + 3]) for i in range(0, len(digits), 3)]


def unperm(token, perm):
    src = [0, 0, 0]
    for j, source_pos in enumerate(perm):
        src[source_pos] = token[j]
    return src


def encode(pair_digits, filler, perm):
    ds = list(pair_digits)
    ds.extend([filler] * ((-len(ds)) % 3))
    return [tuple(src[p] for p in perm) for src in pack(ds)]


def menu_passes(bodies, filler, markers):
    passing = []
    for perm in PERMS:
        for include in (False, True):
            for direction in ("forward", "reverse"):
                checks = []
                for i, body in enumerate(bodies):
                    n = len(body) + int(include)
                    if n % 2 == 0:
                        continue
                    tokens = ([markers[i]] if include else []) + body
                    digits = [d for tok in tokens for d in unperm(tok, perm)]
                    if direction == "reverse":
                        digits.reverse()
                    checks.append(digits[-1] == filler)
                if checks and all(checks):
                    passing.append({"perm": list(perm), "include_marker_count": include,
                                    "direction": direction})
    return passing


def run():
    filler = 4  # fixed in advance for this capability fixture
    units, seeds = (1, 2, 4, 5, 7, 8), (0, 1, 2, 3, 4, 0)
    planted_perm = PERMS[4]
    bodies = [encode([(seed + j) % 5 for j in range(2 * m)], filler, planted_perm)
              for m, seed in zip(units, seeds)]
    markers = [(seed, (seed + 1) % 5, (seed + 2) % 5) for seed in seeds]
    positive = menu_passes(bodies, filler, markers)
    if not any(x["perm"] == list(planted_perm) and not x["include_marker_count"]
               and x["direction"] == "forward" for x in positive):
        raise RuntimeError("planted positive setting was not recovered")
    if sum(len(b) % 2 for b in bodies) != 3:
        raise RuntimeError("odd body count changed")
    # Break both forward/reverse endpoint neighborhoods in every body.
    negative = [list(b) for b in bodies]
    for body in negative:
        for ti in {0, len(body) - 1}:
            body[ti] = (0, 0, 0)
    negative_survivors = menu_passes(negative, filler, markers)
    if negative_survivors:
        raise RuntimeError("negative left a survivor at the fixed filler 4")
    print({"fixed_filler": filler, "body_trigram_counts": [len(b) for b in bodies],
           "positive_survivors": positive, "negative_survivors": negative_survivors,
           "settings_tested": len(PERMS) * 2 * 2,
           "rule": "odd-count body endpoints share fixed filler after one common slot/direction transform"})


if __name__ == "__main__":
    run()
