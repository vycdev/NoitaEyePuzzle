"""Conjugated fork-action graph and exact first-return predictions."""

from collections import defaultdict
from fractions import Fraction


def compose(left, right):
    return tuple(left[site] for site in right)


def inverse(action):
    return tuple(sorted(range(len(action)), key=action.__getitem__))


def conjugate(action, move, back):
    return compose(back, compose(action, move))


def reader_orbits(actions):
    """Return the orbit of each site under the positive action words."""
    orbits = {}
    for seed in range(len(actions[0])):
        if seed in orbits:
            continue
        sites = {seed}
        pending = [seed]
        while pending:
            site = pending.pop()
            for action in actions:
                target = action[site]
                if target not in sites:
                    sites.add(target)
                    pending.append(target)
        orbit = tuple(sorted(sites))
        orbits.update(dict.fromkeys(orbit, orbit))
    return orbits


def histogram_summary(occupancy, risk, events):
    early_risk, late_risk = sum(risk[:4]), sum(risk[4:])
    early_events, late_events = sum(events[:4]), sum(events[4:])
    undefined = [name for name, count in (
        ("early_risk", early_risk), ("late_risk", late_risk),
        ("early_events", early_events),
    ) if count == 0]
    h = None if undefined else str(Fraction(late_events * early_risk, late_risk * early_events))
    return {
        "occupancy": occupancy, "risk": risk, "first": events,
        "zero_risk_lags": [lag for lag, value in enumerate(risk, 1) if value == 0],
        "pooled": [early_risk, late_risk, early_events, late_events],
        "H_undefined": undefined, "H": h,
    }


def prefixes(first, second):
    return tuple(sorted(set(first).union(second))[:2])


def product(word, actions):
    result = tuple(range(len(actions[0])))
    for letter in word:
        result = compose(result, actions[int(letter)])
    return result


def reader_probe(actions, readers, fork, word):
    left, right = (actions[index] for index in fork)
    equalities = []
    for step, letter in enumerate(word):
        site = readers[letter]
        equalities.append(left[site] == right[site])
        if step + 1 < len(word):
            move = actions[letter]
            back = inverse(move)
            left, right = conjugate(left, move, back), conjugate(right, move, back)
    return {
        "delta": list(compose(inverse(left), right)), "reader": site,
        "equalities": equalities, "left": list(left), "right": list(right),
    }


def class_record(mass, words, actions):
    return {
        "count": mass,
        "words": list(words),
        "distinct_prefix_products": (
            product(words[0][:-1], actions) != product(words[1][:-1], actions)
            if len(words) == 2 else None
        ),
    }


def terminal_classes(live, examples, readers, orbits, actions):
    """Classify the last nonempty layer without conflating readers or the sink."""
    relative = defaultdict(list)
    for (left, right), mass in live.items():
        delta = compose(inverse(left), right)
        for letter, site in enumerate(readers):
            assert delta[site] == site
            words = tuple(word + str(letter) for word in examples[left, right])
            strict = {
                "left": list(left), "right": list(right),
                **class_record(mass[0], words, actions),
            }
            relative[delta, orbits[site], site].append(strict)
    rows = []
    for (delta, orbit, site), strict_rows in sorted(relative.items()):
        words = tuple(sorted(word for row in strict_rows for word in row["words"])[:2])
        rows.append({
            "delta": list(delta), "orbit": list(orbit), "reader": site,
            **class_record(sum(row["count"] for row in strict_rows), words, actions),
            "action_pairs": sorted(strict_rows, key=lambda row: (row["left"], row["right"])),
        })
    return rows


def predict(actions, readers, fork, laws):
    """Run the unconditional and killed transfers on the same action graph."""
    arity = len(readers)
    inverses = [inverse(move) for move in actions]
    orbits = reader_orbits(actions)
    assert laws[0] == (1,) * arity
    unit_mass = (1,) * len(laws)
    one_fork = (actions[fork[0]], actions[fork[1]])
    all_states = {one_fork: unit_mass}
    live = {one_fork: unit_mass}
    examples = {one_fork: ("",)}
    denominators = [sum(law) for law in laws]
    letter_weights = tuple(zip(*laws))
    occupancies, risks, events = ([[0] * 8 for _ in laws] for _ in range(3))
    edges = {}
    terminal = None
    support = [{"depth": 0, "prefixes": 1, "action_pairs": 1}]

    def outgoing(pair):
        left, right = pair
        return tuple(
            (left[site] == right[site], (conjugate(left, move, back), conjugate(right, move, back)))
            for site, move, back in zip(readers, actions, inverses)
        )

    for step in range(8):
        all_next = defaultdict(lambda: [0] * len(laws))
        live_next = defaultdict(lambda: [0] * len(laws))
        next_examples = {}
        for pair, all_mass in all_states.items():
            if pair not in edges:
                edges[pair] = outgoing(pair)
            live_mass = live.get(pair)
            for letter, ((returns, target), weights) in enumerate(zip(edges[pair], letter_weights)):
                next_mass = all_next[target]
                if live_mass is not None and not returns:
                    survived = live_next[target]
                    extended = tuple(word + str(letter) for word in examples[pair])
                    next_examples[target] = prefixes(next_examples.get(target, ()), extended)
                for law_index, weight in enumerate(weights):
                    increment = all_mass[law_index] * weight
                    next_mass[law_index] += increment
                    if returns:
                        occupancies[law_index][step] += increment
                    if live_mass is not None:
                        increment = live_mass[law_index] * weight
                        risks[law_index][step] += increment
                        if returns:
                            events[law_index][step] += increment
                        else:
                            survived[law_index] += increment

        if live and not live_next and step < 7:
            terminal = {
                "lag": step + 1,
                "classes": terminal_classes(live, examples, readers, orbits, actions),
            }
        for law_index, denominator in enumerate(denominators):
            scale = denominator ** (7 - step)
            for array in (occupancies, risks, events):
                array[law_index][step] *= scale
        support.append({
            "depth": step + 1, "prefixes": sum(mass[0] for mass in live_next.values()),
            "action_pairs": len(live_next),
        })
        all_states, live, examples = all_next, live_next, next_examples

    return {
        "fork": list(fork), "terminal": terminal, "support": support,
        "laws": [histogram_summary(*masses) for masses in zip(occupancies, risks, events)],
    }
