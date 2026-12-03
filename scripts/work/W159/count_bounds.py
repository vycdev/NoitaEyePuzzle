"""Order-independent witnesses for the two W159 tag rules."""

from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, product
from random import Random
import signal
from time import perf_counter

import replay
from trial import ALPHABET, KEYWORDS, NAMES, NOTE, PACKET_LENGTHS, ROOT, SEED, read_eye
from rank_transfer import pin, write


CATEGORIES = ((2, 0), (2, 1), (3, 0), (3, 1), (3, 2))
PROTOCOL_HEADER = "### Follow-up 1 as fixed before running\n"
RESULT = ROOT / "results/work/W159/count_bounds.json"


def occurrence_bound(observed, allow_phase):
    n = sum(observed)
    width = len(observed)
    quotient, remainder = divmod(n, width)
    offsets = range(width) if allow_phase else range(1)
    deficits = []
    for phase in offsets:
        demand = tuple(quotient + ((i - phase) % width < remainder) for i in range(width))
        literal = Counter((phase + step) % width for step in range(n))
        assert demand == tuple(literal[i] for i in range(width))
        deficits.append(sum(max(0, a - b) for a, b in zip(observed, demand)))
    return min(deficits)


def residue_sizes(n):
    return [len(range(residue, n, 6)) for residue in range(6)]


def position_bound(n, demands, phase):
    sizes = residue_sizes(n)
    eligible = [sum(1 << r for r in range(6) if (r + phase) % width == tag)
                for width, tag in CATEGORIES]
    maximum, witness = 0, []
    for subset in range(1, 1 << len(CATEGORIES)):
        allowed, required = 0, 0
        choices = []
        for i, count in enumerate(demands):
            if subset & (1 << i):
                allowed |= eligible[i]
                required += count
                choices.append(CATEGORIES[i])
        room = sum(size for i, size in enumerate(sizes) if allowed & (1 << i))
        if required - room > maximum:
            maximum, witness = required - room, [choices, required, room]
    assert maximum == position_flow(n, demands, phase)
    return maximum, witness


def position_flow(n, demands, phase):
    source, sink = 11, 12
    residual = [{} for _ in range(13)]

    def edge(before, after, cap):
        residual[before][after] = cap
        residual[after][before] = 0

    for i, ((width, tag), count) in enumerate(zip(CATEGORIES, demands)):
        edge(source, i, count)
        for residue in range(6):
            if (residue + phase) % width == tag:
                edge(i, 5 + residue, n)
    counts = Counter(index % 6 for index in range(n))
    for residue in range(6):
        edge(5 + residue, sink, counts[residue])

    total = 0
    while True:
        parent = {source: None}
        queue = deque([source])
        while queue and sink not in parent:
            node = queue.popleft()
            for other, value in residual[node].items():
                if value and other not in parent:
                    parent[other] = node
                    queue.append(other)
        if sink not in parent:
            return n - total
        path = []
        child = sink
        while child != source:
            before = parent[child]
            path.append((before, child))
            child = before
        amount = min(residual[before][after] for before, after in path)
        for before, after in path:
            residual[before][after] -= amount
            residual[after][before] += amount
        total += amount


def categories(counts, pools):
    combined = Counter()
    for block in pools:
        for tag, glyph in enumerate(block):
            combined[len(block), tag] += counts[glyph]
    return [combined[category] for category in CATEGORIES]


def panel_bounds(body, pools):
    counts = Counter(body)
    fixed, free, failed = 0, 0, []
    histograms = [tuple(counts[glyph] for glyph in block) for block in pools]
    for letter, counts_in_pool in zip(ALPHABET, histograms):
        fixed += occurrence_bound(counts_in_pool, False)
        need = occurrence_bound(counts_in_pool, True)
        free += need
        if need:
            failed.append({"symbol": letter, "counts": counts_in_pool, "minimum_tag_changes": need})
    demands = categories(counts, pools)
    assert sum(demands) == len(body)
    position = [position_bound(len(body), demands, offset) for offset in range(6)]
    return {"length": len(body), "occurrence_zero": fixed, "occurrence_free": free,
            "occurrence_witnesses": failed, "position_demands": demands,
            "position_by_phase": [value for value, _ in position],
            "position_certificates": [witness for _, witness in position]}


def pool_graph(bodies, chart):
    histogram = [Counter(body) for body in bodies]
    independent_counts = [{glyph: body.count(glyph) for glyph in chart} for body in bodies]
    neighbors = {glyph: set() for glyph in chart}
    conflicts = {}
    for a, b in combinations(chart, 2):
        offending = [i for i, counts in enumerate(histogram) if abs(counts[a] - counts[b]) > 1]
        assert offending == [i for i, counts in enumerate(independent_counts)
                             if max(counts[a], counts[b]) >= min(counts[a], counts[b]) + 2]
        if offending:
            i = offending[0]
            conflicts[a, b] = [NAMES[i], histogram[i][a], histogram[i][b]]
        else:
            neighbors[a].add(b)
            neighbors[b].add(a)
    return neighbors, conflicts


def graph_certificate(bodies, chart):
    neighbors, conflicts = pool_graph(bodies, chart)
    independent_sets = []
    for first in chart:
        independent = [first]
        left = set(chart) - neighbors[first] - {first}
        while left:
            chosen = min(left, key=lambda glyph: (len(neighbors[glyph] & left), glyph))
            independent.append(chosen)
            left -= neighbors[chosen] | {chosen}
        independent_sets.append(tuple(sorted(independent)))
    largest = min(independent_sets, key=lambda values: (-len(values), values))
    witnesses = [[a, b, *conflicts[a, b]] for a, b in combinations(largest, 2)]
    for a, b, name, count_a, count_b in witnesses:
        tape = bodies[NAMES.index(name)]
        assert tape.count(a) == count_a and tape.count(b) == count_b and abs(count_a - count_b) > 1
    isolated = [a for a in chart if not neighbors[a]]
    eligible = [a for a in chart if any(neighbors[a] & neighbors[b] for b in neighbors[a])]
    return {"compatible_pairs": sum(map(len, neighbors.values())) // 2, "isolated": isolated,
            "triangle_eligible": eligible, "pairwise_incompatible_labels": largest,
            "incompatibility_witnesses": witnesses}


def tiny_controls():
    counts = Counter()
    for n, phase in product(range(6), range(6)):
        optimum = {}
        for tape in product(range(len(CATEGORIES)), repeat=n):
            observed = tuple(tape.count(i) for i in range(len(CATEGORIES)))
            mismatches = sum((index + phase) % CATEGORIES[group][0] != CATEGORIES[group][1]
                             for index, group in enumerate(tape))
            optimum[observed] = min(optimum.get(observed, n), mismatches)
            counts["position_tapes"] += 1
        for histogram, want in optimum.items():
            assert position_bound(n, histogram, phase)[0] == want
            counts["position_histograms"] += 1

    for width, n in product((2, 3), range(7)):
        legal = [Counter((offset + k) % width for k in range(n)) for offset in range(width)]
        for observed in product(range(n + 1), repeat=width):
            if sum(observed) != n:
                continue
            matches = [sum(min(observed[i], counts[i]) for i in range(width)) for counts in legal]
            assert occurrence_bound(observed, False) == n - matches[0]
            assert occurrence_bound(observed, True) == n - max(matches)
            counts["occurrence_histograms"] += 1
    return dict(counts)


def planted_controls():
    chart = tuple(range(83))
    pools = list(replay.letter_codes(chart, ALPHABET).values())
    rng = Random(SEED + 100_000)
    checks = Counter()
    for index in range(8):
        width = len(KEYWORDS[index % len(KEYWORDS)])
        orders = [rng.sample(range(width), width) for _ in range(2)]
        occurrence_packet = []
        for length in PACKET_LENGTHS:
            blocks = rng.choices(range(len(pools)), k=length)
            clocks = [rng.randrange(len(pool)) for pool in pools]
            offset = rng.randrange(6)
            occurrence, position = [], []
            for i, b in enumerate(blocks):
                block = pools[b]
                occurrence.append(block[clocks[b] % len(block)])
                position.append(block[(i + offset) % len(block)])
                clocks[b] += 1
            occ_cipher = replay.grid_encode(occurrence, orders)
            pos_cipher = replay.grid_encode(position, orders)
            assert panel_bounds(occ_cipher, pools)["occurrence_free"] == 0
            assert panel_bounds(pos_cipher, pools)["position_by_phase"][offset] == 0
            occurrence_packet.append(occ_cipher)
            checks["occurrence_bodies"] += 1
            checks["position_bodies"] += 1
        neighbors, _ = pool_graph(occurrence_packet, chart)
        for pool in pools:
            assert all(b in neighbors[a] for a, b in combinations(pool, 2))
        checks["true_partition_compatible"] += 1
    return dict(checks)


def main():
    signal.alarm(120)
    started = perf_counter()
    note = NOTE.read_text(encoding="utf-8")
    protocol = note.split(PROTOCOL_HEADER, 1)[1].split("\n### ", 1)[0].strip()
    tiny = tiny_controls()
    controls = planted_controls()
    _, eyes, chart = read_eye()
    pools = list(replay.letter_codes(chart, ALPHABET).values())
    results = {}
    for frame, bodies in (("keep_66", eyes), ("drop_66", [body[1:] for body in eyes])):
        results[frame] = {
            "panel_bounds": {name: panel_bounds(body, pools) for name, body in zip(NAMES, bodies)},
            "pool_graph": graph_certificate(bodies, chart),
        }
    receipt = {"protocol_sha256": sha256(protocol.encode("utf-8")).hexdigest(),
               "implementation": pin(ROOT / "scripts/work/W159/count_bounds.py"),
               "tiny": tiny, "supplied_controls": controls, "frames": results}
    write(RESULT, receipt)
    print({"tiny": tiny, "controls": controls, "seconds": round(perf_counter() - started, 6)})
    signal.alarm(0)


if __name__ == "__main__":
    main()
