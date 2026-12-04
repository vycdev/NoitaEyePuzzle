"""Count reference windows with the same within-row equality restrictions."""

import json
import random
import signal
import time
from collections import defaultdict
from itertools import groupby

from profiles import relabel_packet
from trial import N_NULLS, RESULTS, SEED, manifest, read_eyes, shuffle_packet
import source_doubles as kalevala


def first_labels(values):
    seen = {}
    return tuple(seen.setdefault(value, i) for i, value in enumerate(values))


def predecessor(values):
    seen = {}
    result = []
    for i, value in enumerate(values):
        result.append(seen.get(value, -1))
        seen[value] = i
    return tuple(result)


def plan(values, widths):
    start = 0
    rows = []
    for width in widths:
        row = values[start:start + width]
        assert len(row) == width
        rows.append((start, first_labels(row), predecessor(row)))
        start += width
    assert start == len(values)
    return rows


def widths_for(bodies):
    return [tuple(sum(1 for _ in row) for _, row in groupby(body.row_ids)) for body in bodies]


def packet_plan(values, widths):
    return [plan(row, shape) for row, shape in zip(values, widths)]


def opportunities(length, width):
    return (1 << max(0, length - width + 1)) - 1


def source_lags(text, longest):
    masks = defaultdict(lambda: bytearray((len(text) + 7) // 8))
    for pos, char in enumerate(text):
        masks[char][pos // 8] |= 1 << (pos % 8)
    positions = [int.from_bytes(data, 'little') for data in masks.values()]
    result = [0] * longest
    for lag in range(1, longest):
        for present in positions:
            result[lag] |= present & (present >> lag)
    return result


def row_mask(matches, signature, length):
    possible = opportunities(length, len(signature))
    for target, first in enumerate(signature):
        if first != target:
            possible &= matches[target - first] >> first
            if not possible:
                return 0
    for left, lhs in enumerate(signature):
        for right in range(left + 1, len(signature)):
            if lhs != signature[right]:
                possible &= ~(matches[right - left] >> left)
    return possible


def no_double_mask(matches, length, widths):
    possible = opportunities(length, sum(widths))
    start = 0
    for width in widths:
        for offset in range(start, start + width - 1):
            possible &= ~(matches[1] >> offset)
        start += width
    return possible


def mask_from_positions(indices, end):
    collected = bytearray((end + 7) // 8)
    for i in indices:
        collected[i // 8] |= 1 << (i % 8)
    return int.from_bytes(collected, 'little')


class SourceReplay:
    """Independent positions with predecessors and first doubles."""

    def __init__(self, text, longest):
        self.length = len(text)
        self.prior = predecessor(text)
        self.gaps = [[] for _ in range(longest)]
        self.last_repeat = []
        boundary = -1
        for i, previous in enumerate(self.prior):
            if previous >= 0 and i - previous < longest:
                self.gaps[i - previous].append(i)
            boundary = max(boundary, previous)
            self.last_repeat.append(boundary)
        self.first_double = [len(text)] * len(text)
        for i in range(len(text) - 2, -1, -1):
            self.first_double[i] = i if text[i] == text[i + 1] else self.first_double[i + 1]

    def row(self, pattern):
        width = len(pattern)
        end = self.length - width + 1
        if end <= 0:
            return 0
        pairs = [(j, j - previous) for j, previous in enumerate(pattern) if previous >= 0]
        if not pairs:
            return mask_from_positions((i for i in range(end) if self.last_repeat[i + width - 1] < i), end)
        offset, gap = min(pairs, key=lambda pair: (len(self.gaps[pair[1]]), pair[0]))
        starts = []
        for anchor in self.gaps[gap]:
            start = anchor - offset
            if 0 <= start < end and all(
                self.prior[start + i] == start + previous if previous >= 0 else self.prior[start + i] < start
                for i, previous in enumerate(pattern)
            ):
                starts.append(start)
        return mask_from_positions(starts, end)

    def no_doubles(self, widths):
        endpoints = []
        at = 0
        for width in widths:
            endpoints.append((at, at + width - 1))
            at += width
        end = max(0, self.length - at + 1)
        ordered = sorted(endpoints, key=lambda pair: (pair[0] - pair[1], pair[0]))
        good = (start for start in range(end)
                if all(self.first_double[start + a] >= start + b for a, b in ordered))
        return mask_from_positions(good, end)


def population(mask):
    return bin(mask).count('1')


def body_counts(length, rows, width, mask_for):
    possible = opportunities(length, width)
    candidates = possible
    individual = []
    for offset, signature, prior in rows:
        aligns = possible & (mask_for(signature, prior) >> offset)
        individual.append(population(aligns))
        candidates &= aligns
    return individual, candidates


def scan_rune(text, packets, widths):
    longest = max(max(row) for row in widths)
    lags = source_lags(text, longest)
    reference = SourceReplay(text, longest)
    cached = {}
    width_sums = [sum(w) for w in widths]
    no_doubles = [no_double_mask(lags, len(text), w) for w in widths]
    assert no_doubles == [reference.no_doubles(w) for w in widths]

    def mask(signature, prior):
        if signature not in cached:
            cached[signature] = row_mask(lags, signature, len(text))
        return cached[signature]

    for body in packets[0]:
        for offset, signature, prior in body:
            assert mask(signature, prior) == reference.row(prior)
    results = []
    for packet in packets:
        runs = []
        for i, (rows, length) in enumerate(zip(packet, width_sums)):
            individual, exact = body_counts(len(text), rows, length, mask)
            assert exact & no_doubles[i] == exact
            runs.append([max(0, len(text) - length + 1), population(no_doubles[i]),
                         population(exact), *individual])
        results.append(runs)
    return results


def qualify(widths):
    rng = random.Random(20261203327)
    for _ in range(96):
        source = [rng.randrange(4) for _ in range(rng.randrange(8, 39))]
        shape = [rng.randint(2, 7) for _ in range(rng.randint(1, 4))]
        n = sum(shape)
        template = [rng.randrange(4) for _ in range(n)]
        if n <= len(source) and rng.randrange(2):
            start = rng.randrange(len(source) - n + 1)
            template = source[start:start + n]
        pattern = plan(template, shape)
        lags = source_lags(source, max(shape))
        verifier = SourceReplay(source, max(shape))
        no_doubles = no_double_mask(lags, len(source), shape)
        assert no_doubles == verifier.no_doubles(shape)
        _, exact = body_counts(len(source), pattern, n, lambda sig, prior: row_mask(lags, sig, len(source)))
        starts, valid = [], []
        for start in range(len(source) - n + 1):
            row_pairs = []
            comparable = []
            for offset, signature, prior in pattern:
                row = source[start + offset:start + offset + len(signature)]
                row_pairs.extend(row[i] != row[i + 1] for i in range(len(row) - 1))
                comparable.extend((row[i] == row[j]) == (template[offset + i] == template[offset + j])
                                  for i in range(len(row)) for j in range(i))
            if all(row_pairs):
                valid.append(start)
            if all(comparable):
                starts.append(start)
        end = max(0, len(source) - n + 1)
        assert exact == mask_from_positions(starts, end)
        assert no_doubles == mask_from_positions(valid, end)
        for _, signature, prior in pattern:
            assert row_mask(lags, signature, len(source)) == verifier.row(prior)
    for draw in range(16):
        shape = widths[draw % len(widths)]
        length = sum(shape)
        source = [rng.randrange(25) for _ in range(length + 21)]
        start = rng.randrange(22)
        stream = []
        for offset, signature, _ in plan(source[start:start + length], shape):
            mapping = rng.sample(range(83), 25)
            stream.extend(mapping[x] for x in source[start + offset:start + offset + len(signature)])
        original = plan(stream, shape)
        replaced = next(i for i in range(1, shape[0]) if stream[i] != stream[i - 1])
        stream[replaced] = stream[replaced - 1]
        negative = plan(stream, shape)
        lookup = source_lags(source, max(shape))
        ref = SourceReplay(source, max(shape))
        for rows, should_match in ((original, True), (negative, False)):
            _, result = body_counts(len(source), rows, length,
                                    lambda sig, prior: row_mask(lookup, sig, len(source)))
            _, audit = body_counts(len(source), rows, length, lambda sig, prior: ref.row(prior))
            assert result == audit
            assert bool(result & (1 << start)) == should_match
    return {'tiny': 96, 'full_size': 16, 'mutations': 16}


def build_packets(bodies, widths):
    trial = json.loads((RESULTS / 'trial.json').read_text(encoding='utf-8'))
    profiles = json.loads((RESULTS / 'profiles.json').read_text(encoding='utf-8'))
    observed = [body.glyphs for body in bodies]
    original = packet_plan(observed, widths)
    packets = [original]
    rng_histogram = random.Random(SEED)
    rng_relabel = random.Random(20261203321)
    for i in range(N_NULLS):
        shuffled, metadata = shuffle_packet(bodies, rng_histogram)
        assert all(trial['nulls'][i][key] == value for key, value in metadata.items())
        relabeled = relabel_packet(bodies, rng_relabel)
        changed = sum(a != b for ref, row in zip(observed, relabeled) for a, b in zip(ref, row))
        assert profiles['nulls'][i]['relabel_changed'] == changed
        assert original == packet_plan(relabeled, widths)
        packets.append(packet_plan(shuffled, widths))
    return packets


def main():
    signal.alarm(600)
    start = time.perf_counter()
    bodies = read_eyes()
    widths = widths_for(bodies)
    qualification = qualify(widths)
    packets = build_packets(bodies, widths)
    outcomes = {}
    for language in ('EN', 'FI'):
        _, runes = kalevala.load_runes(language)
        for mode in ('letters', 'spaces'):
            totals = [[[0] * (3 + len(shape)) for shape in widths] for _ in packets]
            for rune in runes:
                text = kalevala.normalize(rune, mode)
                observed = scan_rune(text, packets, widths)
                totals = [[[a + b for a, b in zip(at, add)] for at, add in zip(total, packet)]
                          for total, packet in zip(totals, observed)]
            report = {'eyes': totals[0], 'shuffles': totals[1:]}
            outcomes[f'{language}/{mode}'] = report
            print(f'{language}/{mode}', totals[0], flush=True)
    receipt = {'command': 'python3 -B scripts/work/W319/source_shapes.py',
               'fields': ['opportunities', 'no_inside_row_doubles', 'exact_pattern_whole_body', 'each_native_row...'],
               'inputs': [manifest(kalevala.SOURCES[x]) for x in ('EN', 'FI')],
               'widths': widths, 'qualification': qualification, 'outcomes': outcomes,
               'elapsed_seconds': time.perf_counter() - start}
    path = RESULTS / 'source_shapes.json'
    path.write_text(json.dumps(receipt, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
