"""Upper bounds for a single reciprocal clock and chart across atlas copies."""

from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import product
import json
from random import Random
from time import perf_counter, process_time

from copy_projection import affine_clock, independent_clock
from replay import explicit_rows, source_phases
from run import ALPHABET, CLOCKS, RESULT, dump, load_eye, now, read_passages

FIELD = 41
SEED = 2026120313803
CHECK_LIMIT = 1_000_000
TIME_LIMIT = 480


def difference(left, right):
    return tuple((a - b) % FIELD for a, b in zip(left, right))


def plus(left, right):
    return tuple((a + b) % FIELD for a, b in zip(left, right))


def reduce_ascending(vector, equations):
    for pivot, row in sorted(equations.items()):
        factor = vector[pivot]
        if factor:
            vector = tuple((value - factor * part) % FIELD for value, part in zip(vector, row))
    return vector


def pack_mask(sizes):
    bits = 1
    for size in sizes:
        if size > FIELD:
            return False
        bits |= bits << size
    minimum = max(0, sum(sizes) - FIELD)
    return bool((bits & ((1 << (FIELD + 1)) - 1)) >> minimum)


@lru_cache(maxsize=2048)
def forward_necessary(edges):
    if not edges:
        return True
    dimensions = len(next(iter(edges))[2])
    zero = (0,) * dimensions
    adjacency = defaultdict(list)
    for x, y, term in edges:
        adjacency[x].append((y, term))
        adjacency[y].append((x, difference(zero, term)))
    offsets, components, cycles = {}, [], set()
    for root in adjacency:
        if root in offsets:
            continue
        offsets[root] = zero
        component = [root]
        queue = deque(component)
        while queue:
            x = queue.popleft()
            for y, term in adjacency[x]:
                implied = plus(offsets[x], term)
                if y in offsets:
                    cycles.add(difference(implied, offsets[y]))
                else:
                    offsets[y] = implied
                    component.append(y)
                    queue.append(y)
        components.append(component)
    if not pack_mask(list(map(len, components))):
        return False

    equations = {}
    for cycle in cycles:
        residual = reduce_ascending(cycle, equations)
        for pivot, value in enumerate(residual):
            if value:
                if pivot == dimensions - 1:
                    return False
                inverse = pow(value, -1, FIELD)
                equations[pivot] = tuple(part * inverse % FIELD for part in residual)
                break
    return all(
        len({reduce_ascending(offsets[node], equations) for node in group}) == len(group)
        for group in components
    )


def reduce_descending(vector, echelon):
    updated = list(vector)
    for index in range(len(vector) - 2, -1, -1):
        row = echelon[index]
        if row is not None and updated[index]:
            factor = updated[index]
            for j in range(len(vector)):
                updated[j] = (updated[j] - row[j] * factor) % FIELD
    return tuple(updated)


@lru_cache(maxsize=2048)
def reverse_necessary(edges):
    if not edges:
        return True
    dimensions = len(next(iter(edges))[2])
    zero = (0,) * dimensions
    leaders, moves = {}, {}

    def find(token):
        if token not in leaders:
            leaders[token] = token
            moves[token] = zero
        along = list(zero)
        while leaders[token] != token:
            for index, value in enumerate(moves[token]):
                along[index] = (along[index] + value) % FIELD
            token = leaders[token]
        return token, tuple(along)

    echelon = [None] * (dimensions - 1)
    for x, y, term in sorted(edges, reverse=True):
        a, px = find(x)
        b, py = find(y)
        residual = tuple((value + u - v) % FIELD for value, u, v in zip(term, px, py))
        if a != b:
            leaders[b] = a
            moves[b] = residual
            continue
        row = reduce_descending(residual, echelon)
        pivot = next((i for i in range(dimensions - 2, -1, -1) if row[i]), None)
        if pivot is None:
            if row[-1]:
                return False
        else:
            scale = pow(row[pivot], FIELD - 2, FIELD)
            echelon[pivot] = tuple(value * scale % FIELD for value in row)

    classes = defaultdict(set)
    for token in leaders:
        leader, along = find(token)
        coordinate = reduce_descending(along, echelon)
        if coordinate in classes[leader]:
            return False
        classes[leader].add(coordinate)
    total = len(leaders)
    capacities = {0}
    for addresses in classes.values():
        sizes = {s + len(addresses) for s in capacities if s + len(addresses) <= FIELD}
        capacities |= sizes
    return any(s >= total - FIELD for s in capacities)


def packet_arrows(packet, divider, clock, free, passages, trace):
    clocks = [trace(body, divider, clock) for body in packet]
    data = {}
    for passage in passages:
        a, b = passage.source, passage.target
        arrows = set()
        mismatches = 0
        for offset in range(passage.length):
            i, j = passage.start + offset, passage.other_start + offset
            x, y = packet[a][i], packet[b][j]
            if x == divider or y == divider:
                mismatches += int(x != y)
                continue
            ra, active_a = clocks[a][i]
            rb, active_b = clocks[b][j]
            coefficients = [0] * len(packet) if free else []
            if free:
                coefficients[a] -= active_a
                coefficients[b] += active_b
            coefficients.append(rb - ra)
            if x > y:
                x, y = y, x
                coefficients = [-value for value in coefficients]
            arrows.add((x, y, tuple(value % FIELD for value in coefficients)))
        data[passage.name] = (mismatches, frozenset(arrows))
    return data


class CapReached(Exception):
    pass


class Budget:
    def __init__(self):
        self.began = process_time()
        self.calls = Counter()

    def check(self, implementation, condition, edges):
        if self.calls[implementation] >= CHECK_LIMIT or process_time() - self.began >= TIME_LIMIT:
            raise CapReached(implementation)
        self.calls[implementation] += 1
        return condition(edges)


def descending_search(arrows, budget):
    admitted = {0}

    def extend(begin, prefix, edges):
        for index in range(begin, len(arrows)):
            combined = edges | arrows[index]
            if budget.check("depth_first", forward_necessary, combined):
                subset = prefix | (1 << index)
                admitted.add(subset)
                extend(index + 1, subset, combined)

    extend(0, 0, frozenset())
    return admitted


def ascending_search(arrows, budget):
    admitted = {0}
    level = {0: frozenset()}
    while level:
        following = {}
        for prefix, edges in level.items():
            for i in range(prefix.bit_length(), len(arrows)):
                mask = prefix | (1 << i)
                remaining = mask
                while remaining:
                    bit = remaining & -remaining
                    if mask ^ bit not in level:
                        break
                    remaining ^= bit
                if remaining:
                    continue
                combined = edges | arrows[i]
                if budget.check("by_size", reverse_necessary, combined):
                    following[mask] = combined
        admitted.update(following)
        level = following
    return admitted


def run_scans(body, passages, a_cases):
    support_a = {(row[0], row[1], row[2]): row for row in a_cases}
    dividers = sorted(set().union(*map(set, body)))
    budget = Budget()
    comparisons = []
    halted = None
    for divider, clock, free in product(dividers, CLOCKS, (False, True)):
        direct = packet_arrows(body, divider, clock, free, passages, affine_clock)
        audit = packet_arrows(body, divider, clock, free, passages, independent_clock)
        assert direct == audit
        for edits in (0, 1):
            if halted:
                comparisons.append([divider, clock, free, edits, None])
                continue
            eligible = []
            for entry in passages:
                n, edges = direct[entry.name]
                support = support_a[divider, clock, entry.name]
                assert n == len(support[3])
                if n <= edits and support[5 if free else 4]:
                    eligible.append(edges)
            try:
                first = descending_search(eligible, budget)
                second = ascending_search(eligible, budget)
            except CapReached as got:
                halted = str(got)
                comparisons.append([divider, clock, free, edits, None])
                continue
            assert first == second, (divider, clock, free, edits)
            levels = Counter(bin(mask).count("1") for mask in first)
            comparisons.append([divider, clock, free, edits,
                                [levels[level] for level in range(max(levels) + 1)]])
    return comparisons, dict(budget.calls), process_time() - budget.began, halted


def known_overlap_texts(rng, lengths, passages):
    starts = [sum(lengths[:index]) for index in range(len(lengths))]
    parents = list(range(sum(lengths)))

    def find(i):
        while parents[i] != i:
            i = parents[i]
        return i

    for passage in passages:
        for i in range(passage.length):
            source = starts[passage.source] + passage.start + i
            target = starts[passage.target] + passage.other_start + i
            parents[find(source)] = find(target)
    roots = tuple(map(find, range(len(parents))))
    before, after = defaultdict(set), defaultdict(set)
    for start, n in zip(starts, lengths):
        for a, b in zip(roots[start:start + n - 1], roots[start + 1:start + n]):
            after[a].add(b)
            before[b].add(a)
    assignments = {}
    for root in rng.sample(sorted(set(roots)), len(set(roots))):
        previous = [assignments[a] for a in before[root] if a in assignments]
        following = [assignments[b] for b in after[root] if b in assignments]
        if rng.randrange(12) == 0 and root not in after[root] and 82 not in previous + following:
            assignments[root] = 82
            continue
        unavailable = {
            value // 41 * 41 + (value + 1) % 41 for value in previous if value != 82
        } | {
            value // 41 * 41 + (value - 1) % 41 for value in following if value != 82
        }
        assignments[root] = rng.choice([rank for rank in range(82) if rank not in unavailable])
    flat = [ALPHABET[assignments[root]] for root in roots]
    return tuple("".join(flat[start:start + n]) for start, n in zip(starts, lengths))


def controls(lengths, passages):
    rng = Random(SEED)
    receipts = []
    for trial in range(12):
        clock = CLOCKS[trial % len(CLOCKS)]
        free = bool(trial % 2)
        phases = [rng.randrange(41) if free else 0 for _ in lengths]
        chart = tuple(rng.sample(range(83), 83))
        rows = explicit_rows(chart)
        texts = known_overlap_texts(rng, lengths, passages)

        def encode_bodies(bodies):
            packet = []
            for text, initial in zip(bodies, phases):
                q = source_phases(text, clock)
                first = text.find(" ") if clock == "reset" and " " in text else len(text)
                path = [(value + initial * (at <= first)) % FIELD for at, value in enumerate(q)]
                cipher = tuple(rows[row][ALPHABET.index(c)] for row, c in zip(path, text))
                read = "".join(ALPHABET[rows[row].index(glyph)] for row, glyph in zip(path, cipher))
                assert read == text and all(a != b for a, b in zip(cipher, cipher[1:]))
                packet.append(cipher)
            return tuple(packet)

        original = encode_bodies(texts)
        eligible = set()
        for passage in passages:
            for body, start in ((passage.source, passage.start),
                                (passage.target, passage.other_start)):
                eligible.update((body, i) for i in range(start, start + passage.length)
                                if " " not in texts[body][i - 1:i + 2])
        selected, index = rng.choice(sorted(eligible))
        edited_text = list(texts)
        edited_text[selected] = texts[selected][:index] + " " + texts[selected][index + 1:]
        edited = encode_bodies(edited_text)
        shuffled = []
        for body in original:
            keys = [glyph for glyph in chart if glyph != chart[-1]]
            recolor = dict(zip(keys, rng.sample(keys, len(keys))))
            recolor[chart[-1]] = chart[-1]
            shuffled.append(tuple(recolor[glyph] for glyph in body))

        true_counts = []
        for label, packet in (("exact", original), ("one_edit", edited), ("relabel", shuffled)):
            main = packet_arrows(packet, chart[-1], clock, free, passages, affine_clock)
            verify = packet_arrows(packet, chart[-1], clock, free, passages, independent_clock)
            assert main == verify
            count = sum(n for n, _ in main.values())
            assert all(n <= (label == "one_edit") for n, _ in main.values())
            all_arrows = frozenset().union(*(edges for _, edges in main.values()))
            a, b = forward_necessary(all_arrows), reverse_necessary(all_arrows)
            assert a == b
            if label == "relabel":
                shuffled_legal = a
            else:
                assert a and count > 0 if label == "one_edit" else a and count == 0
                true_counts.append(count)

        receipts.append({"clock": clock, "free_start": free,
                         "edited_windows": true_counts[-1], "relabel_passes": shuffled_legal})
    return receipts


def main():
    start, begun = now(), perf_counter()
    passages = read_passages()
    prior = json.loads((RESULT / "copy_projection.json").read_text())
    lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
    plants = controls(lengths, passages)
    verified = now()
    _, body, _, input_hashes = load_eye()
    assert tuple(map(len, body)) == lengths and input_hashes == prior["inputs"]
    cases, calls, search_cpu, halted = run_scans(body, passages, prior["cases"])
    dump(RESULT / "joint_copies.json", {
        "start_utc": start, "plants_verified_utc": verified, "end_utc": now(),
        "seconds": perf_counter() - begun,
        "inputs": input_hashes, "seed": SEED, "plants": plants,
        "search_cpu_seconds": search_cpu, "joint_calls": calls, "stopped_at_cap": halted,
        "columns": ["divider", "clock", "free_initial_starts", "maximum_divider_edits",
                    "compatible_subset_counts_by_size"],
        "cases": cases,
    })


if __name__ == "__main__":
    main()
