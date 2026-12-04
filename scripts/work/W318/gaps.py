"""Check whether an arbitrary forward gap can separate the Manala lines."""
from collections import Counter, defaultdict
from itertools import combinations
import random
from time import perf_counter

from scripts.work.W134.framing import ORDER, eye_bodies, passages
from scripts.work.W306 import sampling
from scripts.work.W318 import clocks, replay, scaling, screen

SEED = 3188650
NULL_SEED = 318865199
DRAWS = 199
LAWS = ("raw", "minus_index", "raw_phase", "index_phase", "scaled_affine")
INDEX = ("raw", "minus_index", "phase", "phase", "scale")


def heads_for(bodies):
    return {(panel, start): body[start:start + 8]
            for panel, body in bodies.items() for start in range(len(body) - 15)}


def indexed_heads(heads):
    index = {name: defaultdict(list) for name in set(INDEX)}
    for (panel, start), raw in heads.items():
        shared = raw[2:]
        clock = tuple((x - start - j) % 83 for j, x in enumerate(shared, 2))
        d1 = clocks.differences(shared)
        d2 = scaling.curvature(shared)
        for label, key in zip(("raw", "minus_index", "phase", "scale"),
                              (shared, clock, d1, scaling.scale_key(d2))):
            index[label][key].append((panel, start))
    return {key: {(a, b) for group in groups.values() for a, b in combinations(group, 2)
                  if a[0] != b[0]} for key, groups in index.items()}


def independently_find_heads(heads):
    by_panel = defaultdict(list)
    for position, head in heads.items():
        left = head[2:]
        curve = tuple((left[j + 2] + left[j] - 2 * left[j + 1]) % 83 for j in range(4))
        pivot = next((i for i, x in enumerate(curve) if x), None)
        by_panel[position[0]].append((position, left, curve, pivot))
    result = {key: set() for key in set(INDEX)}
    for left, right in combinations(by_panel.values(), 2):
        for a, x, s, pivot in left:
            for b, y, t, other_pivot in right:
                if pivot == other_pivot and (
                        pivot is None or all((u * t[pivot] - v * s[pivot]) % 83 == 0 for u, v in zip(s, t))):
                    result["scale"].add((a, b))
                offset = (y[0] - x[0]) % 83
                if any((v - u) % 83 != offset for u, v in zip(x[1:], y[1:])):
                    continue
                result["phase"].add((a, b))
                if offset == 0:
                    result["raw"].add((a, b))
                if offset == (b[1] - a[1]) % 83:
                    result["minus_index"].add((a, b))
    return result


def normalized(body, origin, param):
    scale, phase, slope = param
    return tuple(((raw - phase - (i - origin) * slope) * scaling.INVERSE[scale]) % 83
                 for i, raw in enumerate(body))


def resolve_heads(pair, heads, assignment, law, verify):
    left, right = tuple(heads[position] for position in pair)
    if law == "scaled_affine":
        params = scaling.from_heads(left, right, assignment, verify=verify)
    else:
        params = tuple((1, phase, slope)
                       for phase, slope in clocks.phases(pair, left, right, assignment, law))
    if params is None:
        return None, "degenerate", frozenset()
    core = [normalized(raw, 0, param) for raw, param in zip((left, right), params)]
    forward, inverse = {}, {}
    observations = tuple((leg, j, name, (left, right)[leg][j], rank)
                         for leg, ranks in enumerate(core)
                         for j, (name, rank) in enumerate(zip(replay.SOURCES[assignment ^ leg], ranks)))
    issue = screen.first_conflict(observations, forward, inverse)
    if verify:
        assert issue == replay.first_obstruction(tuple(row[:3] + row[4:] for row in observations))
    return params, "head" if issue else "legal", frozenset(inverse)


def tail_windows(sequence, start, blocked):
    good = {}
    seen = 0
    for j in range(start + 8, len(sequence) - 7):
        tail = sequence[j:j + 8]
        if len(set(tail)) == 8 and blocked.isdisjoint(tail):
            good.setdefault(tail, []).append(j)
            seen += 1
    return good, seen


def match_tails(bodies, pair, assignment, params, blocked, verify, physical):
    coords = tuple(normalized(bodies[panel], start, param)
                   for (panel, start), param in zip(pair, params))
    left, left_seen = tail_windows(coords[0], pair[0][1], blocked)
    right, right_seen = tail_windows(coords[1], pair[1][1], blocked)
    witnesses = {(a, b) for code, a_list in left.items() for a in a_list for b in right.get(code, ())}
    if verify:
        independent = set()
        for a in range(pair[0][1] + 8, len(coords[0]) - 7):
            first = coords[0][a:a + 8]
            if len(set(first) | set(blocked)) != 8 + len(blocked):
                continue
            for b in range(pair[1][1] + 8, len(coords[1]) - 7):
                if all(first[j] == coords[1][b + j] for j in range(8)):
                    independent.add((a, b))
        assert independent == witnesses
        for found in witnesses:
            symbolic = []
            for leg, ((panel, head_start), tail_start, (gain, phase, slope)) in enumerate(zip(pair, found, params)):
                absolute = (*range(head_start, head_start + 8), *range(tail_start, tail_start + 8))
                for token, at in zip(replay.SOURCES[assignment ^ leg], absolute):
                    rank = coords[leg][at]
                    symbolic.append((token, rank))
                    actual = (gain * rank + phase + slope * (at - head_start)) % 83
                    assert actual == bodies[panel][at]
                    if physical is not None:
                        _, digits, value = physical[panel][at]
                        assert value == actual == int(digits, 5)
            assert len(set(symbolic)) == len({x for x, _ in symbolic}) == len({y for _, y in symbolic})
            assert tuple(symbolic[8:12]) == tuple(symbolic[24:28])
    return witnesses, left_seen, right_seen


def scan(bodies, verify=False, physical=None, registered=frozenset()):
    heads = heads_for(bodies)
    potential = indexed_heads(heads)
    if verify:
        assert potential == independently_find_heads(heads)
    counts, records, witnesses, pairs = {}, [], [], set()
    for law, method in zip(LAWS, INDEX):
        stat = Counter()
        for pair in sorted(potential[method]):
            for assignment in (0, 1):
                params, stage, blocked = resolve_heads(pair, heads, assignment, law, verify)
                stat["same_six"] += 1
                stat[stage] += 1
                if stage != "legal":
                    continue
                assert len(blocked) == 9
                stat["legal_registered"] += pair in registered
                stat["legal_post_opening"] += min(x[1] for x in pair) >= 24
                found, first_tails, second_tails = match_tails(
                    bodies, pair, assignment, params, blocked, verify, physical
                )
                stat["legal_tail_pairs"] += first_tails * second_tails
                stat["exact"] += len(found)
                if verify:
                    records.append((law, pair, assignment, params, first_tails, second_tails, len(found)))
                for a, b in sorted(found):
                    witnesses.append((law, pair, assignment, a, b))
                    pairs.add(tuple(sorted(location[0] for location in pair)))
        counts[law] = stat
    score = screen.matched_pairs(pairs)
    assert score == replay.matching(pairs)
    return counts, records, witnesses, score


def plant(rng, trial):
    law = LAWS[trial % 5]
    assignment = trial // 5 % 2
    selected = sorted(rng.sample(ORDER, 2), key=ORDER.index)
    pair = tuple((panel, rng.randrange(2, 9)) for panel in selected)
    tails = tuple(start + 8 + rng.randrange(1, 11) for _, start in pair)
    if law == "raw":
        params = ((1, 0, 0), (1, 0, 0))
    elif law == "minus_index":
        params = tuple((1, start, 1) for _, start in pair)
    elif law == "scaled_affine":
        a, b = rng.sample(range(83), 2)
        params = ((1, 0, a), (rng.randrange(2, 83), rng.randrange(83), b))
    else:
        slope = int(law == "index_phase")
        params = ((1, 0, slope), (1, rng.randrange(1, 83), slope))
    features = tuple((*range(start, start + 8), *range(tail, tail + 8))
                     for (_, start), tail in zip(pair, tails))
    for _ in range(4096):
        chart = dict(zip(screen.TOKENS, rng.sample(range(83), 17)))
        emitted = tuple(tuple((gain * chart[token] + p + (j - start) * slope) % 83
                              for j, token in zip(visit, replay.SOURCES[assignment ^ leg]))
                        for leg, (visit, (_, start), (gain, p, slope)) in enumerate(zip(features, pair, params)))
        if not all(all(x != y for x, y in zip(seq[:7], seq[1:8]))
                   and all(x != y for x, y in zip(seq[8:15], seq[9:])) for seq in emitted):
            continue
        if emitted[1][8] == emitted[1][15]:
            continue  # The rotated raw string uses this edge.
        if law == "scaled_affine" and not any(scaling.curvature(emitted[0][2:8])):
            continue
        break
    else:
        raise RuntimeError("Could not build a legal gap plant")

    which = (0, 4, 1, 7)[trial % 4]
    gain, p, slope = params[1]
    coord = tails[1] + which
    raw_candidates = [((gain * g + p + (coord - pair[1][1]) * slope) % 83)
                      for g in sorted(set(range(83)) - set(chart.values()))]
    reference = emitted[1][8:]
    neighbors = set(reference[max(0, which - 1):which + 2])
    changed = list(reference)
    changed[which] = rng.choice([glyph for glyph in raw_candidates if glyph not in neighbors])
    rotated = reference[4:] + reference[:4]

    # Fill remaining cells to agree across the three controls and respect every boundary.
    panels = {body: [None] * 38 for body in ORDER}
    for (body, _), cells, burst in zip(pair, features, emitted):
        for j, raw in zip(cells, burst):
            panels[body][j] = {raw}
    for j, raw in enumerate(rotated):
        panels[pair[1][0]][tails[1] + j].update((raw, changed[j]))
    for vals in panels.values():
        for j, item in enumerate(vals):
            if item is None:
                before = vals[j - 1] if j else set()
                after = vals[j + 1] if j + 1 < len(vals) else set()
                avoid = (before or set()) | (after or set())
                vals[j] = {rng.choice([x for x in range(83) if x not in avoid])}
    carrier = {key: [next(iter(v)) for v in group] for key, group in panels.items()}
    packet_bodies = []
    for tail in (reference, changed, rotated):
        carrier[pair[1][0]][tails[1]:tails[1] + 8] = tail
        packet = {key: tuple(group) for key, group in carrier.items()}
        assert all(all(x != y for x, y in zip(body, body[1:])) for body in packet.values())
        packet_bodies.append(packet)
    return packet_bodies, (law, pair, assignment, *tails), which


def controls():
    rng = random.Random(SEED)
    result = []
    for i in range(24):
        carriers, nominated, change = plant(rng, i)
        records = [scan(packet, verify=True) for packet in carriers]
        assert nominated in records[0][2]
        assert not any(nominated in x[2] for x in records[1:])
        result.append((nominated, change, [len(x[2]) for x in records]))
    return result


def main():
    start, begin = screen.utc(), perf_counter()
    plants = controls()
    hashes = {}
    bodies = eye_bodies(hashes)
    atlas = passages(hashes)
    registered = {setting.legs for setting in screen.menu(atlas)}
    physical = replay.physical_bodies()
    assert bodies == {panel: tuple(cell[-1] for cell in group) for panel, group in physical.items()}
    counts, records, witnesses, score = scan(bodies, verify=True, physical=physical, registered=registered)
    weights = [(len(b) - 15) * (len(b) - 14) // 2 for b in bodies.values()]
    proposals = sum(x * y for x, y in combinations(weights, 2)) * len(LAWS) * 2
    rng = random.Random(NULL_SEED)
    null = []
    for _ in range(DRAWS):
        packets = {panel: sampling.euler_reorder(body, rng) for panel, body in bodies.items()}
        stats, _, _, value = scan(packets)
        null.append([stats, value])
    tail = 1 + sum(value >= score for _, value in null)
    negatives = tuple(sum(bool(row[2][index]) for row in plants) for index in (1, 2))
    screen.write_receipt("gaps.json", {
        "start": start, "end": screen.utc(), "seconds": perf_counter() - begin, "inputs": hashes,
        "plant_seed": SEED, "plants": plants, "false_negative_class_passes": negatives,
        "framing_law_settings": proposals, "eye": counts, "legal_heads": records,
        "eye_witnesses": witnesses, "eye_score": score, "null_seed": NULL_SEED, "nulls": null,
        "inclusive_tail": [tail, DRAWS + 1],
        "lead": max(negatives) <= 2 and score >= 2 and tail / (DRAWS + 1) <= .05,
    })
    print("seconds", perf_counter() - begin, "menu", proposals, "counts", counts, "negative", negatives, "tail", tail)


if __name__ == "__main__":
    main()
