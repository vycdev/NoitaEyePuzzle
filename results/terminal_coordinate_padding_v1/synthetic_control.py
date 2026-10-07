"""Synthetic test for a fixed post-transposition terminal direction filler."""
from itertools import permutations

PERMS = tuple(permutations(range(3)))


def pack(digits):
    if len(digits) % 3:
        raise ValueError("complete triples required")
    return [tuple(digits[i:i + 3]) for i in range(0, len(digits), 3)]


def inverse_slot_permutation(observed, perm):
    # Encoder writes observed[j] = source[perm[j]].
    source = [0, 0, 0]
    for j, source_pos in enumerate(perm):
        source[source_pos] = observed[j]
    return tuple(source)


def encode_body(pair_digits, filler, perm):
    digits = list(pair_digits)
    pad = (-len(digits)) % 3
    digits.extend([filler] * pad)
    return [tuple(source[pos] for pos in perm) for source in pack(digits)]


def expanded(tokens, perm):
    return [d for token in tokens for d in inverse_slot_permutation(token, perm)]


def signature(tokens_by_body, filler, include_marker_count=False, direction="forward"):
    # Synthetic marker values are used only to exercise the declared menu.
    # Actual omitted-marker bodies do not supply these values.
    results = []
    for body_idx, body in enumerate(tokens_by_body):
        count = len(body) + int(include_marker_count)
        if count % 2 == 0:
            continue
        digits = expanded(body, current_perm)
        if include_marker_count:
            digits = list(expanded([markers[body_idx]], current_perm)) + digits
        if direction == "reverse":
            digits.reverse()
        results.append(digits[-1] == filler)
    return bool(results) and all(results)


def menu_passes(tokens_by_body, filler, marker_tokens):
    global current_perm, markers
    markers = marker_tokens
    passing = []
    for perm in PERMS:
        current_perm = perm
        for include in (False, True):
            for direction in ("forward", "reverse"):
                checks = []
                usable = True
                for i, body in enumerate(tokens_by_body):
                    if (len(body) + include) % 2 == 0:
                        continue
                    digits = expanded(body, perm)
                    if include:
                        digits = expanded([marker_tokens[i]], perm) + digits
                    if direction == "reverse":
                        digits.reverse()
                    checks.append(digits[-1] == filler)
                if checks and all(checks):
                    passing.append({"perm": list(perm), "include_marker_count": include,
                                    "direction": direction})
    return passing


def run():
    filler = 4
    # Two coordinate digits per source unit. m=1,4,7 produce odd output N.
    units = (1, 2, 4, 5, 7, 8)
    seeds = (0, 1, 2, 3, 4, 0)
    bodies = []
    markers = []
    for m, seed in zip(units, seeds):
        pair_digits = [(seed + j) % 5 for j in range(2 * m)]
        bodies.append(encode_body(pair_digits, filler, PERMS[4]))
        markers.append((seed, (seed + 1) % 5, (seed + 2) % 5))
    # The declared planted menu must recover the shared filler; odd-count bodies use p=1.
    planted = menu_passes(bodies, filler, markers)
    if {tuple(x["perm"]) for x in planted} == set():
        raise RuntimeError("planted positive was not recovered")
    odd_indices = [i for i, body in enumerate(bodies) if len(body) % 2]
    if len(odd_indices) != 3:
        raise RuntimeError("unexpected odd-body count")
    # A scoped negative overwrites all possible endpoints (first/last token, every slot)
    # in each odd body, making every allowed direction/permutation endpoint disagree.
    negative = [list(body) for body in bodies]
    for i in odd_indices:
        for ti in {0, len(negative[i]) - 1}:
            negative[i][ti] = (0, 0, 0)
    # All 12 direction/permutation settings in both marker-count conventions must fail.
    passing_negative = menu_passes(negative, filler, markers)
    if passing_negative:
        raise RuntimeError("negative endpoint mutation left a menu survivor")
    print({"filler": filler, "body_trigram_counts": [len(x) for x in bodies],
           "odd_count_bodies": len(odd_indices), "positive_menu_survivors": planted,
           "negative_menu_survivors": passing_negative,
           "settings_tested": len(PERMS) * 2 * 2,
           "rule": "odd T requires one shared filler at terminal digit after declared inverse slot/direction"})


if __name__ == "__main__":
    run()
