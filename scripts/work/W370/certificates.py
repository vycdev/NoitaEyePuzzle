"""Chart-free short-cycle certificates for the literal +1 feedback law."""

import random
from collections import Counter, defaultdict, deque
from itertools import permutations

import independent
import model

WIDE = frozenset(model.ORDINARY + ".,?!:;'-")
WIDE_UNMARKED = WIDE - set(":;?")


def verify_rank_identities():
    ranks = range(83)
    widest = {model.RANK[c] for c in WIDE_UNMARKED}
    pairs = triples = 0
    for a in ranks:
        assert (a - a - 1) % 83 == 82
        assert model.ALPHABET[82] not in WIDE
        for b in ranks:
            if a == b:
                continue
            forward, backward = (b - a - 1) % 83, (a - b - 1) % 83
            assert max(forward, backward) > 29
            assert forward not in widest or backward not in widest
            pairs += 1
    for a, b in permutations(range(1, 83), 2):
        labels = (0, a, b)
        p = [(v - u - 1) % 83 for u, v in zip(labels, labels[1:] + labels[:1])]
        assert max(p) > 25
        assert max(p) > 29 or min(p) >= 22
        triples += 1
    return {"loop_cases": 83, "ordered_distinct_pairs": pairs, "anchored_triangles": triples}


def verify_witnesses(packet, witnesses):
    seen = set()
    for group, cycles in witnesses.items():
        length = {"loops": 1, "reversals": 2, "triangles": 3}[group]
        for cycle in cycles:
            assert len(cycle) == length
            edges = []
            for panel, t in cycle:
                assert 5 <= t < len(packet[panel]) - 1
                assert (panel, t) not in seen
                seen.add((panel, t))
                edges.append((packet[panel][t - 4], packet[panel][t + 1]))
            assert len({a for a, _ in edges}) == length
            assert all(a[1] == b[0] for a, b in zip(edges, edges[1:] + edges[:1]))


def short_cycles(packet):
    occurrences = defaultdict(deque)
    for panel, body in enumerate(packet):
        assert body[0] == 66
        for t, (a, b) in enumerate(zip(body[1:], body[6:]), start=5):
            occurrences[a, b].append((panel, t))
    vertices = sorted({glyph for occurrence in occurrences for glyph in occurrence})
    loop_witnesses = []
    pair_witnesses = []
    triangle_witnesses = []
    for a in vertices:
        while occurrences[a, a]:
            loop_witnesses.append((occurrences[a, a].popleft(),))
        for b in vertices:
            if b <= a:
                continue
            while occurrences[a, b] and occurrences[b, a]:
                pair_witnesses.append((occurrences[a, b].popleft(), occurrences[b, a].popleft()))
    successors = {a: sorted(b for b in vertices if occurrences[a, b]) for a in vertices}
    for a in vertices:
        for b in successors[a]:
            if b <= a:
                continue
            for c in successors[b]:
                if c <= a or b == c:
                    continue
                while occurrences[a, b] and occurrences[b, c] and occurrences[c, a]:
                    triangle_witnesses.append(tuple(
                        occurrences[edge].popleft() for edge in ((a, b), (b, c), (c, a))
                    ))
    witnesses = {"loops": loop_witnesses, "reversals": pair_witnesses, "triangles": triangle_witnesses}
    verify_witnesses(packet, witnesses)
    loop_count, pair_count = independent_counts(packet)
    assert loop_count == len(loop_witnesses) and pair_count == len(pair_witnesses)
    triangle_count = len(triangle_witnesses)
    return {
        "loops": loop_count, "reversals": pair_count, "triangles": triangle_count,
        "min_outside_30": loop_count + pair_count,
        "min_outside_26": loop_count + pair_count + triangle_count,
        "min_outside_wide_or_marked": loop_count + pair_count,
        "triangle_cells_22_to_29_if_all_30": 3 * triangle_count,
    }, witnesses


def independent_counts(packet):
    balances = defaultdict(lambda: [0, 0])
    loops = 0
    for row in packet:
        for lane in range(5):
            lane_values = row[1 + lane::5]
            for a, b in zip(lane_values, lane_values[1:]):
                if a == b:
                    loops += 1
                else:
                    key = (min(a, b), max(a, b))
                    balances[key][int(a > b)] += 1
    mass = sum(a + b for a, b in balances.values())
    imbalance = sum(abs(a - b) for a, b in balances.values())
    return loops, (mass - imbalance) // 2


def verify_supplied_packet(packet, candidates):
    body, witnesses = short_cycles(packet)
    text = [c[5:] for c in candidates]
    assert sum(c not in model.ORDINARY for row in text for c in row) >= body["min_outside_30"]
    assert sum(not ("A" <= c <= "Z") for row in text for c in row) >= body["min_outside_26"]
    assert sum(c not in WIDE_UNMARKED for row in text for c in row) >= body["min_outside_wide_or_marked"]
    for triangle in witnesses["triangles"]:
        ranks = [model.RANK[candidates[panel][t]] for panel, t in triangle]
        assert max(ranks) > 29 or min(ranks) >= 22
    return body


def qualify(controls, sizes, seed):
    # Each tuple is one lane. Their interleaving has two loops, a reverse
    # pair and two disjoint directed three-cycles after removing the pair.
    lanes = ((0, 0, 1, 0, 0), (2, 3, 4, 2, 5), (6, 7, 8, 6, 9),
             (10, 11, 12, 13, 14), (15, 16, 17, 18, 19))
    constructed = (66,) + tuple(x for hits in zip(*lanes) for x in hits)
    counting, _ = short_cycles((constructed,))
    assert [counting[key] for key in ("loops", "reversals", "triangles")] == [2, 1, 2]
    rng = random.Random(seed)
    glyphs = tuple(range(83))
    found = Counter()
    for draw in range(controls):
        word = model.SEEDS[draw % len(model.SEEDS)]
        # Alternate sparse prose-like palettes, a wider palette and the full universe.
        alphabet = (
            model.ALPHABET[:26], model.ORDINARY, "".join(c for c in model.ALPHABET if c in WIDE),
            model.ALPHABET,
        )[draw % 4]
        candidates = tuple("".join(rng.choices(alphabet, k=size - 1)) for size in sizes)
        packet = tuple(independent.encode(plain, word, "plaintext", glyphs) for plain in candidates)
        assert all(model.decode(body, word, "plaintext", glyphs) == plain for body, plain in zip(packet, candidates))
        counts = verify_supplied_packet(packet, candidates)
        found.update(counts)
    return {"field_cases": verify_rank_identities(), "constructed": counting,
            "plant_packets": controls, "plant_seed": seed, "plant_counter_totals": dict(found)}
