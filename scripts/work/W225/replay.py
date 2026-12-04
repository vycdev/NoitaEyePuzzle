"""Independent physical card-list enumeration for the W225 panel."""

from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
from math import prod


def destinations(actions):
    result = []
    for action in actions:
        routing = [None] * len(action)
        for new_slot, old_slot in enumerate(action):
            assert routing[old_slot] is None
            routing[old_slot] = new_slot
        result.append(routing)
    return result


def move_decks(left, right, routing):
    moved_left = [None] * len(routing)
    moved_right = [None] * len(routing)
    for source, target in enumerate(routing):
        moved_left[target] = left[source]
        moved_right[target] = right[source]
    return moved_left, moved_right


@lru_cache(maxsize=None)
def weighted_words(laws):
    return tuple(
        (word, tuple(prod(law[letter] for letter in word) for law in laws))
        for word in product(range(len(laws[0])), repeat=8)
    )


def physical_histograms(actions, readers, fork, laws):
    routing = destinations(actions)
    before_fork = list(range(len(actions[0])))
    branch_left, _ = move_decks(before_fork, before_fork, routing[fork[0]])
    branch_right, _ = move_decks(before_fork, before_fork, routing[fork[1]])
    start_left, start_right = readers[fork[0]], readers[fork[1]]
    all_hits = [[0] * 8 for _ in laws]
    first_hits = [[0] * 8 for _ in laws]
    word_bank = weighted_words(laws)
    for word, weights in word_bank:
        left, right = branch_left, branch_right
        old_left, old_right = start_left, start_right
        hit_lags = []
        for step, letter in enumerate(word):
            site = readers[letter]
            card_left, card_right = left[site], right[site]
            assert card_left != old_left and card_right != old_right
            if card_left == card_right:
                hit_lags.append(step)
            old_left, old_right = card_left, card_right
            if step < 7:
                left, right = move_decks(left, right, routing[letter])
        if hit_lags:
            for weight, occupied, first in zip(weights, all_hits, first_hits):
                first[hit_lags[0]] += weight
                for step in hit_lags:
                    occupied[step] += weight

    results = []
    for law, occupied, first in zip(laws, all_hits, first_hits):
        remaining = sum(law) ** 8
        risk = []
        for hit_mass in first:
            risk.append(remaining)
            assert 0 <= hit_mass <= remaining
            remaining -= hit_mass
        pooled = [sum(risk[:4]), sum(risk[4:]), sum(first[:4]), sum(first[4:])]
        er, lr, ef, lf = pooled
        early = Fraction(ef, er) if er else None
        late = Fraction(lf, lr) if lr else None
        undefined = []
        if early is None:
            undefined.append("early_risk")
        if late is None:
            undefined.append("late_risk")
        if ef == 0:
            undefined.append("early_events")
        results.append({
            "occupancy": occupied, "risk": risk, "first": first, "pooled": pooled,
            "zero_risk_lags": [lag for lag in range(1, 9) if not risk[lag - 1]],
            "H_undefined": undefined,
            "H": str(late / early) if early and late is not None else None,
        })
    return results, len(word_bank)


def word_trace(actions, readers, fork, word):
    """Record emitted cards and the three decks before the last emission."""
    routing = destinations(actions)
    common = list(range(len(actions[0])))
    left, _ = move_decks(common, common, routing[fork[0]])
    right, _ = move_decks(common, common, routing[fork[1]])
    emission_pairs = []
    for step, letter in enumerate(word):
        site = readers[letter]
        emission_pairs.append((left[site], right[site]))
        if step + 1 < len(word):
            left, right = move_decks(left, right, routing[letter])
            common, _ = move_decks(common, common, routing[letter])
    delta = [left.index(card) for card in right]
    return {
        "delta": delta, "reader": readers[word[-1]], "emissions": emission_pairs,
        "left": [common.index(card) for card in left],
        "right": [common.index(card) for card in right], "prefix_deck": common,
    }


def orbit_from_physical_edges(actions, seed):
    component = {seed}
    while True:
        expanded = component.copy()
        for action in actions:
            for destination, source in enumerate(action):
                if destination in component or source in component:
                    expanded.update((destination, source))
        if expanded == component:
            return sorted(component)
        component = expanded


def physical_terminal(actions, readers, fork, result):
    """Recover terminal classes from short physical words, after counting full words."""
    zeros = result["zero_risk_lags"]
    if not zeros:
        return None
    last_lag = zeros[0] - 1
    grouped = defaultdict(lambda: defaultdict(list))
    for word in product(range(len(readers)), repeat=last_lag):
        trace = word_trace(actions, readers, fork, word)
        bits = [a == b for a, b in trace["emissions"]]
        if any(bits[:-1]):
            continue
        assert bits[-1], (fork, word, bits)
        key = (tuple(trace["delta"]), trace["reader"])
        pair = (tuple(trace["left"]), tuple(trace["right"]))
        grouped[key][pair].append(("".join(map(str, word)), trace["prefix_deck"]))

    def fields(members):
        members = sorted(members)
        return {
            "count": len(members), "words": [word for word, _ in members[:2]],
            "distinct_prefix_products": members[0][1] != members[1][1] if len(members) >= 2 else None,
        }

    classes = []
    for (delta, site), strict_groups in sorted(grouped.items()):
        strict_rows = [
            {"left": list(left), "right": list(right), **fields(members)}
            for (left, right), members in sorted(strict_groups.items())
        ]
        classes.append({
            "delta": list(delta), "orbit": orbit_from_physical_edges(actions, site), "reader": site,
            **fields([item for members in strict_groups.values() for item in members]),
            "action_pairs": strict_rows,
        })
    classes.sort(key=lambda row: (row["delta"], row["orbit"], row["reader"]))
    return {"lag": last_lag, "classes": classes}


def validate_legal_key(actions, readers):
    for letter, routing in enumerate(destinations(actions)):
        assert len(readers) == len(set(readers))
        assert routing[readers[letter]] not in readers


def check_fork_swap(forks):
    by_fork = {tuple(row["fork"]): row for row in forks}
    for a, b in permutations(range(3), 2):
        assert by_fork[a, b]["laws"] == by_fork[b, a]["laws"]
