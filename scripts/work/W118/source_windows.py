"""Two independent exact checks of the source-window digraph equality pattern."""

import itertools
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass

import trial

BASE = len(trial.ALPHABET)
LETTER_RANKS = frozenset(i for i, symbol in enumerate(trial.ALPHABET)
                         if symbol in "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
BY_RANK = {symbol: rank for rank, symbol in enumerate(trial.ALPHABET)}


@dataclass(frozen=True)
class Query:
    packet: str
    body: str
    phase: int
    symbols: bytes

    @property
    def pairs(self):
        return tuple(make_pairs(self.symbols, self.phase))


def make_pairs(symbols, phase):
    return [BASE * a + b for a, b in zip(symbols[phase::2], symbols[phase + 1::2])]


def prior_distances(pairs):
    history = {}
    distances = []
    for i, pair in enumerate(pairs):
        distances.append(i - history[pair] if pair in history else 0)
        history[pair] = i
    return distances


def indexed_stream(wire):
    distances = prior_distances(wire)
    index = defaultdict(list)
    last_repeat = -1
    last_repeats = []
    for i, distance in enumerate(distances):
        if distance:
            index[distance].append(i)
            last_repeat = max(last_repeat, i - distance)
        last_repeats.append(last_repeat)
    return distances, index, last_repeats


def predecessor_matches(length, phase, pattern, streams, source_length):
    repeated = [(offset, distance) for offset, distance in enumerate(pattern) if distance]
    new = [offset for offset, distance in enumerate(pattern) if not distance]
    matches = []
    seen = 0
    for parity, (distances, index, last_repeats) in enumerate(streams):
        first = (phase - parity + 1) // 2
        last = (source_length - length + phase - parity) // 2
        assert last + len(pattern) <= len(distances)
        seen += max(0, last + 1 - first)
        if not repeated:
            matches.extend(2 * start + parity - phase for start in range(first, last + 1)
                           if last_repeats[start + len(pattern) - 1] < start)
            continue
        offset, distance = min(repeated, key=lambda item: len(index.get(item[1], ())))
        tracked = index.get(distance, ())
        low = bisect_left(tracked, first + offset)
        high = bisect_left(tracked, last + offset + 1)
        candidates = (stop - offset for stop in tracked[low:high])
        for start in candidates:
            if any(distances[start + i] != expected for i, expected in repeated):
                continue
            if any(0 < distances[start + i] <= i for i in new):
                continue
            matches.append(2 * start + parity - phase)
    assert seen == source_length - length + 1
    return sorted(matches)


def first_uses(pairs):
    first = {}
    return tuple(first.setdefault(pair, i) for i, pair in enumerate(pairs))


def prepare_windows(queries):
    targets = {}
    for query in queries:
        pairs = query.pairs
        collision_count = sum(n * (n - 1) // 2 for n in Counter(pairs).values())
        by_collision = targets.setdefault(len(pairs), {})
        by_signature = by_collision.setdefault(collision_count, {})
        by_signature.setdefault(first_uses(pairs), []).append(query)
    return targets


def rolling_matches(source, streams, queries):
    hits = {query: [] for query in queries}
    windows = 0
    for size, by_collision in prepare_windows(queries).items():
        for parity, stream in enumerate(streams):
            counts = [0] * BASE**2
            collision_count = 0
            for pair in stream[:size]:
                collision_count += counts[pair]
                counts[pair] += 1
            for left in range(len(stream) - size + 1):
                if left:
                    old = stream[left - 1]
                    counts[old] -= 1
                    collision_count -= counts[old]
                    new = stream[left + size - 1]
                    collision_count += counts[new]
                    counts[new] += 1
                group = by_collision.get(collision_count)
                if not group:
                    continue
                signature = first_uses(stream[left:left + size])
                for query in group.get(signature, ()):
                    start = 2 * left + parity - query.phase
                    if 0 <= start <= len(source) - len(query.symbols):
                        hits[query].append(start)
            windows += len(stream) - size + 1
    return {query: sorted(starts) for query, starts in hits.items()}, windows


def literal_singletons_agree(source, start, query):
    end = len(query.symbols) - ((len(query.symbols) - query.phase) % 2)
    return (query.symbols[:query.phase] == source[start:start + query.phase]
            and query.symbols[end:] == source[start + end:start + len(query.symbols)])


def make_plant(source, start, body_length, phase):
    original = source[start:start + body_length]
    emitted = bytearray(original)
    for stop in range(phase, len(original) - 1, 2):
        key = 2 * (BASE * original[stop] + original[stop + 1]) + 17
        emitted[stop:stop + 2] = bytes(divmod(key % BASE**2, BASE))
    changed = bytearray(emitted)
    digraphs = make_pairs(emitted, phase)
    repeats = prior_distances(digraphs)
    if any(repeats):
        changed_pair = next(i for i, distance in enumerate(repeats) if distance)
        absent = next(pair for pair in range(BASE**2) if pair not in digraphs)
        start_pair = phase + 2 * changed_pair
        changed[start_pair:start_pair + 2] = bytes(divmod(absent, BASE))
    else:
        changed[phase + 2:phase + 4] = changed[phase:phase + 2]
    assert first_uses(make_pairs(emitted, phase)) != first_uses(make_pairs(changed, phase))
    return bytes(emitted), bytes(changed)


def add_plants(source):
    cases = [(0, trial.LENGTHS[0], 0), (1, trial.LENGTHS[1], 1),
             (len(source) - trial.LENGTHS[-2], trial.LENGTHS[-2], 1),
             (len(source) - trial.LENGTHS[-1] - 1, trial.LENGTHS[-1], 0)]
    queries = {}
    for i, (start, body_length, phase) in enumerate(cases):
        valid, changed = make_plant(source, start, body_length, phase)
        queries[Query("plant", str(i), phase, valid)] = (start, True)
        queries[Query("changed", str(i), phase, changed)] = (start, False)
    return queries


def real_queries(eyes):
    all_packets = [("Eye", eyes)]
    all_packets.extend((key, rows) for key, rows, _ in trial.null_packets(eyes))
    return [
        Query(tag, name, phase, bytes(BY_RANK[s] for s in body))
        for tag, bodies in all_packets for name, body in zip(trial.NAMES, bodies)
        for phase in (0, 1)
    ]


def modes(books):
    for language, (first, second) in books.items():
        full = first + bytes([BY_RANK[" "]]) + second
        yield language + "-W060", full
        yield language + "-letters", bytes(rank for rank in full if rank in LETTER_RANKS)


def matches_for_source(source, base_queries, progress=None):
    planted = add_plants(source)
    queries = [*base_queries, *planted]
    wires = [make_pairs(source, phase) for phase in (0, 1)]
    indexed = [indexed_stream(wire) for wire in wires]
    checked, windows = rolling_matches(source, wires, queries)
    if progress is not None:
        progress("rolling comparison complete")
    exact_windows = 0
    results = {}
    cached = {}
    for query in queries:
        key = (len(query.symbols), query.phase, tuple(prior_distances(query.pairs)))
        if key not in cached:
            cached[key] = predecessor_matches(*key, indexed, len(source))
        matches = cached[key]
        assert matches == checked[query]
        updated = [start for start in matches if literal_singletons_agree(source, start, query)]
        if query in planted:
            planted_start, expected = planted[query]
            assert (planted_start in updated) == expected
            assert (planted_start in matches) == expected
        exact_windows += len(source) - len(query.symbols) + 1
        results.setdefault(query.packet, []).append({
            "body": query.body, "phase": query.phase, "pairs": len(query.pairs),
            "distinct_pairs": len(set(query.pairs)), "matches": len(matches),
            "with_singletons": len(updated),
            "first_and_last": [matches[0], matches[-1]] if matches else [],
            "planted_start": planted[query][0] if query in planted else None,
        })
    return {"characters": len(source), "window_comparisons": exact_windows,
            "rolling_windows": windows, "queries": results}


def small_exact_controls():
    """Scan all binary sources through length seven with shorter query words."""
    completed = 0
    symbols = [0, 1]
    for length in range(4, 8):
        for source in itertools.product(symbols, repeat=length):
            source = bytes(source)
            wires = [make_pairs(source, phase) for phase in (0, 1)]
            indexed = [indexed_stream(wire) for wire in wires]
            queries = [Query("toy", str(k), phase, bytes(word))
                       for k, word in enumerate(itertools.product(symbols, repeat=4))
                       for phase in (0, 1)]
            fast, _ = rolling_matches(source, wires, queries)
            for query in queries:
                expected = []
                expected_pairs = query.pairs
                for start in range(len(source) - len(query.symbols) + 1):
                    pair_window = make_pairs(source[start:start + len(query.symbols)], query.phase)
                    if all((expected_pairs[i] == expected_pairs[j]) == (pair_window[i] == pair_window[j])
                           for i, j in itertools.combinations(range(len(expected_pairs)), 2)):
                        expected.append(start)
                assert fast[query] == predecessor_matches(
                    len(query.symbols), query.phase, prior_distances(query.pairs), indexed, len(source)
                ) == expected
                completed += 1
    return completed
