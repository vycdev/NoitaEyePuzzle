"""Common inverse syllable chart with two allowable glyph names per unit."""
from collections import Counter, defaultdict
from itertools import combinations
import random
from time import perf_counter

from scripts.work.W134.framing import ORDER, eye_bodies, passages
from scripts.work.W306 import sampling
from scripts.work.W318 import clocks, replay, screen

SEED = 31880824
NULL_SEED = 318808199
DRAWS = 199


def normalize(bodies, law):
    return {panel: tuple((rank - j) % 83 if law == "minus_index" else rank for j, rank in enumerate(body))
            for panel, body in bodies.items()}


def evaluate(left, right, assignment, verify=False):
    first, second = (tuple(zip(replay.SOURCES[k], seq)) for k, seq in zip((assignment, assignment ^ 1), (left, right)))
    known = first[:12] + second[:8]
    names = {rank: token for token, rank in known}
    training = len(set(known)) == len(names)
    predictions = tuple((index, names.get(rank), token)
                        for index, (token, rank) in enumerate(second[8:12]))
    both = first + second
    token_counts = Counter(Counter(token for token, _ in both).values())
    assert token_counts == {1: 2, 2: 15}
    exact = len(set(both)) == len({rank for _, rank in both})
    correct = sum(predicted == token for _, predicted, token in predictions) if training else 0
    if verify:
        for cells, expected in ((known, training), (both, exact)):
            assert expected == all(x != y or u == v for (u, x), (v, y) in combinations(cells, 2))
        if training:
            explained = [next((u for u, x in known if x == r), None) for _, r in second[8:12]]
            assert explained == [p for _, p, _ in predictions]
        if exact:
            aliases = defaultdict(set)
            for family, rank in both:
                aliases[family].add(rank)
            assert all(len(group) <= 2 for group in aliases.values())
    return exact, correct, training


def qualify(bodies, verify=False, physical=None):
    counts, matches, edges = {}, [], set()
    for law in screen.LAWS:
        windows = clocks.catalog(normalize(bodies, law))
        index = defaultdict(list)
        for key, window in windows.items():
            index[window[8:12]].append(key)
        candidates = {(a, b) for group in index.values() for a, b in combinations(group, 2) if a[0] != b[0]}
        if verify:
            groups = defaultdict(list)
            for position, window in windows.items():
                groups[position[0]].append((position, window))
            direct = {(a, b) for left, right in combinations(groups.values(), 2)
                      for a, x in left for b, y in right
                      if x[8] == y[8] and x[9] == y[9] and x[10] == y[10] and x[11] == y[11]}
            assert direct == candidates

        stats = Counter()
        for pair in sorted(candidates):
            stats["coincident_four"] += 1
            first, second = (windows[pos] for pos in pair)
            for assignment in (0, 1):
                exact, correct, training = evaluate(first, second, assignment, verify)
                stats["trained"] += training
                if exact:
                    assert correct == 4
                    edges.add(tuple(sorted(location[0] for location in pair)))
                    stats["qualified"] += 1
                    matches.append((law, pair, assignment))
                    if physical:
                        for leg, (panel, start) in enumerate(pair):
                            for j, rank in enumerate((first, second)[leg]):
                                _, digits, value = physical[panel][start + j]
                                reemitted = (rank + start + j) % 83 if law == "minus_index" else rank
                                assert reemitted == value == int(digits, 5)
        counts[law] = stats
    score = screen.matched_pairs(edges)
    assert score == replay.matching(edges)
    return counts, matches, score


def plant(rng, trial):
    law = screen.LAWS[trial % 2]
    assignment = trial // 2 % 2
    panels = sorted(rng.sample(ORDER, 2), key=ORDER.index)
    pair = tuple((panel, rng.randrange(2, 10)) for panel in panels)
    for _ in range(4096):
        names = rng.sample(range(83), 30)
        prime = dict(zip(screen.TOKENS, names[:17]))
        second = dict(zip((name for name in screen.TOKENS if name not in screen.TAIL[:4]), names[17:]))
        aliases = (prime, dict(prime, **second))
        raw_rows = [
            tuple((chart[token] + start + j) % 83 if law == "minus_index" else chart[token]
                  for j, token in enumerate(replay.SOURCES[assignment ^ leg]))
            for leg, ((_, start), chart) in enumerate(zip(pair, aliases))
        ]
        if all(all(a != b for a, b in zip(raw, raw[1:])) for raw in raw_rows):
            break
    else:
        raise RuntimeError("Could not construct a legal alias plant")
    carrier = {key: [None] * 27 for key in ORDER}
    for (panel, start), raw in zip(pair, raw_rows):
        carrier[panel][start:start + 16] = raw
    for body in carrier.values():
        for i, raw in enumerate(body):
            if raw is None:
                excluded = body[max(0, i - 1):i + 2]
                body[i] = rng.choice([rank for rank in range(83) if rank not in excluded])
    positive = {panel: tuple(row) for panel, row in carrier.items()}
    panel, start = pair[1]

    def modified(offset, pool):
        i = start + offset
        ranks = [(u + i) % 83 if law == "minus_index" else u for u in pool]
        row = list(positive[panel])
        row[i] = rng.choice([raw for raw in ranks if raw not in row[i - 1:i + 2]])
        return {**positive, panel: tuple(row)}

    new_alias = modified(8 + trial // 4 % 4, sorted(set(range(83)) - set(names)))
    clash = modified(15, [prime[token] for token in replay.SOURCES[assignment][:8]])
    return (positive, new_alias, clash), (law, pair, assignment)


def controls():
    rng = random.Random(SEED)
    rows = []
    for trial in range(24):
        packets, nominated = plant(rng, trial)
        law, pair, assignment = nominated
        grades, successes = [], []
        for packet in packets:
            windows = clocks.catalog(normalize(packet, law))
            grades.append(evaluate(*(windows[loc] for loc in pair), assignment, True))
            _, fits, _ = qualify(packet, verify=True)
            successes.append(len(fits))
            assert (nominated in fits) == (packet is packets[0])
        assert grades == [(True, 4, True), (True, 3, True), (False, 4, True)]
        rows.append((nominated, grades, successes))
    return rows


def main():
    start, begin = screen.utc(), perf_counter()
    plants = controls()
    hashes = {}
    bodies = eye_bodies(hashes)
    atlas = passages(hashes)
    physical = replay.physical_bodies()
    assert bodies == {panel: tuple(cell[-1] for cell in group) for panel, group in physical.items()}
    registered = Counter()
    for setting in screen.menu(atlas):
        reader = normalize(bodies, setting.law)
        first, second = (reader[panel][start:start + 16] for panel, start in setting.legs)
        exact, number, trained = evaluate(first, second, setting.assignment, True)
        registered[setting.law, exact, number, trained] += 1
    counts, matches, score = qualify(bodies, verify=True, physical=physical)
    rng = random.Random(NULL_SEED)
    null = []
    for _ in range(DRAWS):
        surrogate = {panel: sampling.euler_reorder(body, rng) for panel, body in bodies.items()}
        stages, _, value = qualify(surrogate)
        null.append([stages, value])
    tail = 1 + sum(value >= score for _, value in null)
    negatives = tuple(sum(bool(row[2][index]) for row in plants) for index in (1, 2))
    menu_size = 4 * sum((len(x) - 15) * (len(y) - 15) for x, y in combinations(bodies.values(), 2))
    screen.write_receipt("aliases.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "inputs": hashes,
        "plant_seed": SEED, "plants": plants, "negative_anywhere": negatives, "expanded_menu": menu_size,
        "registered": [[*key, value] for key, value in registered.items()], "eye": counts,
        "matches": matches, "eye_score": score, "null_seed": NULL_SEED, "nulls": null,
        "inclusive_tail": [tail, DRAWS + 1],
        "lead": max(negatives) <= 2 and score >= 2 and tail / (DRAWS + 1) <= .05,
    })
    print("seconds", perf_counter() - begin, "menu", menu_size,
          "atlas", registered, "eye", counts, "negative", negatives, "tail", tail)


if __name__ == "__main__":
    main()
