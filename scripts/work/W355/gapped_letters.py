#!/usr/bin/env python3
"""W355 Follow-up 3: finite equality-pattern census with two explicit letter gaps."""

import hashlib
import json
import random
import time
from collections import Counter
from itertools import permutations, product

from alignment_rescue import bounds, pattern
from movable_forecast import random_inverses, remapped
from replay_qin import literals, physical_cells
from screen_qin import CHART_GLYPHS, GLYPHS, JSON, OUTPUT, ensure_no_doubles

ORDERS = tuple(permutations(range(3)))
CONTROL_SEED = 2026120535507
NULL_SEEDS = (2026120535508, 2026120535509)


def compact(name, receipt):
    data = (json.dumps(receipt, separators=(',', ':')) + '\n').encode()
    assert len(data) < 1024**2
    (OUTPUT / name).write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def max_gap_sum(starts, pair):
    ranges = [bounds(seams, pair) for seams in starts]
    return min(end - start for start, end in ranges) - 9


def specs(starts):
    for pair in (0, 1):
        limit = max_gap_sum(starts, pair)
        for a in range(limit + 1):
            for b in range(limit - a + 1):
                if a or b:
                    for down, order in product(('GAO', 'WEI'), ORDERS):
                        yield pair, a, b, down, order


def letter_offsets(a, b):
    return (tuple(range(3)) + tuple(range(3 + a, 6 + a)) + tuple(range(6 + a + b, 9 + a + b)),
            tuple(range(3)) + tuple(range(3 + a, 6 + a)), tuple(range(3)))


def roles(a, b, down):
    return tuple(zip(literals('letter', down), letter_offsets(a, b)))


def eligible(body, span, text, offsets):
    left, right = span
    source = pattern(text)
    return tuple((start - left, projected) for start in range(left, right - offsets[-1])
                 for projected in (tuple(body[start + offset] for offset in offsets),)
                 if pattern(projected) == source)


def replay_eligible(body, seams, pair, a, b, down, rank):
    """Independent physical indexing from whole syllable blocks, with relation cardinalities."""
    start, stop = seams[:2] if pair else (1, seams[0])
    syllables = (('GAN', 'YAN', 'ZHI'), ('GAN', 'GAO'), (down,))[rank]
    skip = ((a, b), (a,), ())[rank]
    width = 3 * len(syllables) + sum(skip)
    seen = []
    for anchor in range(start, stop + 1 - width):
        cursor = anchor
        chunks = []
        for index in range(len(syllables)):
            chunks.extend(body[cursor:cursor + 3])
            cursor += 3 + (skip[index] if index < len(skip) else 0)
        source = ''.join(syllables)
        relation = set(zip(source, chunks))
        if len(relation) == len(set(source)) == len(set(chunks)):
            seen.append((anchor - start, tuple(chunks)))
    return tuple(seen)


def candidate_lists(bodies, starts, pair, a, b, down, cache):
    by_rank = roles(a, b, down)
    result = []
    for index, (body, seams) in enumerate(zip(bodies, starts)):
        group = []
        for rank, (text, offsets) in enumerate(by_rank):
            key = index, pair, text, offsets
            if key not in cache:
                choices = eligible(body, bounds(seams, pair), text, offsets)
                assert choices == replay_eligible(body, seams, pair, a, b, down, rank)
                cache[key] = choices
            group.append(cache[key])
        result.append(tuple(group))
    return by_rank, tuple(result)


def matching_charts(words, first_windows):
    joined = ''.join(words)
    tokens = tuple(sorted(set(joined)))
    token_indices = tuple(tokens.index(letter) for letter in joined)
    first_positions = tuple(joined.index(token) for token in tokens)
    charts = {}
    oracle = set()
    for (a, x), (b, y), (c, z) in product(*first_windows):
        glyphs = x + y + z
        chart = tuple(glyphs[index] for index in first_positions)
        if len(set(chart)) == len(tokens) and all(ch == chart[token] for ch, token in zip(glyphs, token_indices)):
            charts.setdefault(chart, (a, b, c))
        relation = set(zip(joined, glyphs))
        if len(relation) == len(set(glyphs)) == len(tokens):
            oracle.add(tuple(sorted(relation)))
    assert oracle == {tuple(zip(tokens, chart)) for chart in charts}
    return tokens, charts


def prepare(first, starts, menu):
    assert len(first) == 3
    catalog = {}
    sealed = {}
    for setting in menu:
        pair, a, b, down, order = setting
        by_rank, chosen = candidate_lists(first, starts[:3], pair, a, b, down, catalog)
        words = tuple(by_rank[rank][0] for rank in order)
        local = tuple(choices[rank] for choices, rank in zip(chosen, order))
        tokens, charts = matching_charts(words, local)
        if charts:
            sealed[setting] = (tokens, tuple(sorted(charts.items())))
    return sealed, len(catalog)


def forecast(heldout, starts, sealed):
    assert len(heldout) == 6
    catalog = {}
    hits = []
    for setting, (tokens, charts) in sealed.items():
        pair, a, b, down, order = setting
        by_rank, candidates = candidate_lists(heldout, starts[3:], pair, a, b, down, catalog)
        placed = tuple(candidates[index][order[index % 3]] for index in range(6))
        by_panel = [{window: offset for offset, window in reversed(choices)} for choices in placed]
        for chart, training_offsets in charts:
            mapping = dict(zip(tokens, chart))
            predictions = tuple(tuple(mapping[ch] for ch in by_rank[rank][0]) for rank in order)
            if all(predictions[i % 3] in index for i, index in enumerate(by_panel)):
                offsets = tuple(index[predictions[i % 3]] for i, index in enumerate(by_panel))
                for i, (body, native, offset) in enumerate(zip(heldout, starts[3:], offsets)):
                    left = bounds(native, pair)[0] + offset
                    # Reapply each letter at its declared projected coordinate.
                    pattern_cells = by_rank[order[i % 3]][1]
                    reread = tuple(body[left + k] for k in pattern_cells)
                    assert reread == predictions[i % 3]
                hits.append((setting, chart, training_offsets, offsets))
    return hits


def unary_coverage(bodies, starts, menu, sealed):
    catalog = {}
    rows = []
    for setting in menu:
        pair, a, b, down, order = setting
        _, chosen = candidate_lists(bodies, starts, pair, a, b, down, catalog)
        counts = tuple(len(local[order[index % 3]]) for index, local in enumerate(chosen))
        rows.append((setting, counts, len(sealed[setting][1]) if setting in sealed else 0))
    return rows, len(catalog)


def plant(lengths, starts, setting, placements, rng, independent):
    pair, a, b, down, order = setting
    by_rank = roles(a, b, down)
    tokens = sorted(set(''.join(text for text, _ in by_rank)))
    charts = [dict(zip(tokens, rng.sample(CHART_GLYPHS, len(tokens)))) for _ in range(3 if independent else 1)]
    packet = []
    injected = []
    for i, (length, native, offset) in enumerate(zip(lengths, starts, placements)):
        word, indices = by_rank[order[i % 3]]
        chart = charts[i // 3] if independent else charts[0]
        anchor = bounds(native, pair)[0] + offset
        cells = [66] + [None] * (length - 1)
        for token, at in zip(word, indices):
            cells[anchor + at] = chart[token]
        for at in range(1, length):
            if cells[at] is None:
                avoid = cells[at - 1:at] + cells[at + 1:at + 2]
                cells[at] = rng.choice([glyph for glyph in GLYPHS if glyph not in avoid])
        assert len(cells) == length and cells[0] == 66 and ensure_no_doubles(cells)
        readings = replay_eligible(cells, native, pair, a, b, down, order[i % 3])
        projection = dict(readings)[offset]
        assert projection == tuple(chart[token] for token in word)
        injected.append(projection)
        packet.append(tuple(cells))
    return tuple(packet), injected


def controls(lengths, starts):
    rng = random.Random(CONTROL_SEED)
    results = []
    for i, (down, order, pair) in enumerate(product(('GAO', 'WEI'), ORDERS, (0, 1))):
        limit = max_gap_sum(starts, pair)
        a, b = ((0, 1), (1, 0), (1, 1), (0, limit), (limit, 0), (limit // 2, limit - limit // 2))[i % 6]
        setting = pair, a, b, down, order
        by_rank = roles(a, b, down)
        placements = tuple(rng.randrange(high - low - by_rank[order[j % 3]][1][-1])
                           for j, native in enumerate(starts) for low, high in (bounds(native, pair),))
        for independent in (False, True):
            packet, injected = plant(lengths, starts, setting, placements, rng, independent)
            sealed, _ = prepare(packet[:3], starts, (setting,))
            hits = forecast(packet[3:], starts, sealed)
            triplets = [sum(injected[first:first + 3], ()) for first in (0, 3, 6)]
            exact = triplets[0] == triplets[1] == triplets[2]
            assert setting in sealed
            if exact:
                assert hits
            results.append((setting, placements, independent, exact, len(hits), sum(map(len, injected))))
    return results


def group_nulls(heldout, starts, sealed, pins, seed, observed):
    rng = random.Random(seed)
    totals = []
    for _ in range(399):
        inverse = tuple(random_inverses(pins, rng) for _ in range(2))
        packet = remapped(heldout, inverse)
        totals.append(len({hit[0] for hit in forecast(packet, starts, sealed)}))
    return dict(seed=seed, pins=sorted(pins), maxima=totals, tail=(1 + sum(n >= observed for n in totals)) / 400)


def main():
    began = time.monotonic()
    native = physical_cells(JSON.read_bytes())
    bodies = tuple(tuple(cell[3] for cell in stream[1:]) for stream, _ in native)
    starts = tuple(native for _, native in native)
    synthetic = controls(tuple(map(len, bodies)), starts)
    positive = sum(exact and not split for _, _, split, exact, _, _ in synthetic)
    negative = sum(exact and split for _, _, split, exact, _, _ in synthetic)
    assert len(synthetic) == 48
    menu = tuple(specs(starts))
    sealed, training_checks = prepare(bodies[:3], starts, menu)
    seal = compact('gapped_seal.json', tuple((setting, entry) for setting, entry in sealed.items()))
    hits = forecast(bodies[3:], starts, sealed)
    coverage, total_checks = unary_coverage(bodies, starts, menu, sealed)
    calls = len({hit[0] for hit in hits})
    if sealed:
        pins = ({66}, {glyph for body in bodies for glyph in body[:16]})
        nulls = [group_nulls(bodies[3:], starts, sealed, fixed, seed, calls) for fixed, seed in zip(pins, NULL_SEEDS)]
    else:
        nulls = [dict(seed=seed, degenerate=True, tail=1.0, draws=0) for seed in NULL_SEEDS]
    signal = positive >= 18 and negative <= 2 and calls > 0 and all(n['tail'] <= .05 for n in nulls)
    compact('gapped.json', dict(seconds=time.monotonic() - began, control_seed=CONTROL_SEED, controls=synthetic,
                                positive=positive, negative=negative, declarations=len(menu),
                                training_replays=training_checks, full_local_replays=total_checks,
                                seal_sha256=seal, trained=len(sealed), coverage=coverage, nulls=nulls,
                                hit_declarations=calls, hit_witnesses=hits, signal=signal))
    print(dict(seconds=time.monotonic() - began, menu=len(menu), positive=positive, false=negative,
               trained=len(sealed), hits=calls, signal=signal,
               complete_local=Counter(setting[0] for setting, local, _ in coverage if all(local))))


if __name__ == '__main__':
    main()
