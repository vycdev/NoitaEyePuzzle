#!/usr/bin/env python3
"""W355 Follow-up 4: independent rank orders conditional on sealed syllable charts."""

import hashlib
import json
import random
import time
from itertools import permutations, product

from alignment_rescue import bounds
from movable_forecast import MENU, moved_forms, random_inverses, remapped, setup, training_declaration
from replay_qin import literals, physical_cells
from screen_qin import CHART_GLYPHS, GLYPHS, JSON, OUTPUT, ensure_no_doubles, save

ORDERS = tuple(permutations(range(3)))
CONTROL_SEED = 2026120535510
NULL_SEEDS = (2026120535511, 2026120535512)


def combined(a, b):
    return min(a, b), a + b


def score_group(panels, predictions):
    counts = tuple(tuple(body[len(expected)].hits(expected) for expected in predictions) for body in panels)
    order = max(ORDERS, key=lambda permutation: sum(counts[slot][rank] for slot, rank in enumerate(permutation)))
    hits = sum(counts[slot][rank] for slot, rank in enumerate(order))
    return hits, order


def rank_indexed(heldout, starts):
    indexed = setup(heldout, starts)
    return tuple(tuple(tuple({length: indexed[3 * group + slot][pair, length] for length in (1, 2, 3)}
                             for slot in range(3)) for pair in (0, 1)) for group in range(2))


def score_menu(panels, seal, inverse):
    report = []
    for row in seal:
        ordered = row['ranked']
        forms = tuple(ordered[row['order'].index(rank)] for rank in range(3))
        maxima = [(0, 0), (0, 0)]
        matches = [[], []]
        for chart, training_offsets in row['charts']:
            pairs = []
            predictions = []
            for group, perm in enumerate(inverse):
                decoded = tuple(perm[glyph] for glyph in chart)
                rank_words = tuple(tuple(decoded[symbol] for symbol in form) for form in forms)
                predictions.append(rank_words)
                pairs.append(tuple(score_group(panels[group][pair], rank_words) for pair in (0, 1)))
            flexible_pairs = tuple(max((0, 1), key=lambda pair: pair_scores[pair][0]) for pair_scores in pairs)
            regimes = ((row['pair'], row['pair']), flexible_pairs)
            for index, (pair_a, pair_b) in enumerate(regimes):
                possibilities = (pairs[0][pair_a], pairs[1][pair_b])
                score = combined(possibilities[0][0], possibilities[1][0])
                maxima[index] = max(score, maxima[index])
                if score == (6, 12):
                    layout = []
                    for group, (pair, (_, order)) in enumerate(zip((pair_a, pair_b), possibilities)):
                        labels = tuple(predictions[group][rank] for rank in order)
                        offsets = tuple(panels[group][pair][slot][len(word)].full[word]
                                        for slot, word in enumerate(labels))
                        layout.append((pair, order, offsets))
                    matches[index].append((chart, training_offsets, layout))
        report.append((maxima, matches))
    return report


def verification_catalog(heldout, starts):
    catalog = {}
    for panel, (body, native) in enumerate(zip(heldout, starts[3:])):
        for pair in (0, 1):
            low, high = native[:2] if pair else (1, native[0])
            for length in (1, 2, 3):
                catalog[panel, pair, length] = tuple(body[i:i + length] for i in range(low, high + 1 - length))
    return catalog


def replay(heldout, starts, seal, result, twist):
    catalog = verification_catalog(heldout, starts)
    rotations, transpose = twist
    for entry, (maxima, matches) in zip(seal, result):
        upward, peer, down = literals('syllable', entry['down'])
        words = (tuple(upward[(i + rotations) % 3] for i in range(3)), peer[::-1] if transpose else peer, down)
        verified = [(0, 0), (0, 0)]
        exact = [0, 0]
        for chart, _ in entry['charts']:
            lookup = dict(zip(entry['tokens'], chart))
            words_by_value = tuple(tuple(lookup[t] for t in word) for word in words)
            table = {}
            for panel, pair, rank in product(range(6), (0, 1), range(3)):
                expected = words_by_value[rank]
                table[panel, pair, rank] = max(sum(a == b for a, b in zip(expected, span))
                                               for span in catalog[panel, pair, len(expected)])
            scores = [[max(sum(table[3 * group + slot, pair, rank] for slot, rank in enumerate(order))
                           for order in ORDERS) for pair in (0, 1)] for group in (0, 1)]
            fixed = entry['pair']
            for case, (a, b) in enumerate(((scores[0][fixed], scores[1][fixed]), (max(scores[0]), max(scores[1])))):
                score = (min(a, b), a + b)
                exact[case] += a == b == 6
                verified[case] = max(verified[case], score)
        assert verified == maxima and exact == list(map(len, matches))
        for choices in matches:
            for chart, _, layout in choices:
                lookup = dict(zip(entry['tokens'], chart))
                for group, (pair, order, offsets) in enumerate(layout):
                    for slot, (rank, offset) in enumerate(zip(order, offsets)):
                        expected = tuple(lookup[t] for t in words[rank])
                        assert catalog[group * 3 + slot, pair, len(expected)][offset] == expected


def plant(lengths, starts, forms, schedule, offsets, rng, independent):
    symbols = sorted(set().union(*map(set, forms)))
    maps = [dict(zip(symbols, rng.sample(CHART_GLYPHS, len(symbols)))) for _ in range(3 if independent else 1)]
    packet = []
    for index, (length, native, offset) in enumerate(zip(lengths, starts, offsets)):
        group, slot = divmod(index, 3)
        pair, order = schedule[group]
        form = forms[order[slot]]
        mapping = maps[group] if independent else maps[0]
        left = bounds(native, pair)[0] + offset
        cells = [66] + [None] * (length - 1)
        cells[left:left + len(form)] = [mapping[token] for token in form]
        for i in range(1, len(cells)):
            if cells[i] is None:
                neighbors = cells[i - 1:i] + cells[i + 1:i + 2]
                cells[i] = rng.choice([glyph for glyph in GLYPHS if glyph not in neighbors])
        assert len(cells) == length and cells[0] == 66 and ensure_no_doubles(cells)
        assert tuple(cells[left:left + len(form)]) == tuple(mapping[token] for token in form)
        packet.append(tuple(cells))
    return tuple(packet)


def controls(lengths, starts):
    rng = random.Random(CONTROL_SEED)
    outcomes = []
    for index, (down, order, pair) in enumerate(MENU):
        alternative = tuple(other for other in ORDERS if other != order)
        holdout_pair = pair if index % 2 == 0 else 1 - pair
        schedule = ((pair, order), (holdout_pair, rng.choice(alternative)), (holdout_pair, rng.choice(alternative)))
        forms = moved_forms(down, (0, False))
        offsets = []
        for panel, native in enumerate(starts):
            group, slot = divmod(panel, 3)
            pair_here, order_here = schedule[group]
            lower, upper = bounds(native, pair_here)
            offsets.append(rng.randrange(upper - lower - len(forms[order_here[slot]]) + 1))
        for independent in (False, True):
            packet = plant(lengths, starts, forms, schedule, offsets, rng, independent)
            seal = (training_declaration(packet[:3], starts, (down, order, pair), (0, False)),)
            scored = score_menu(rank_indexed(packet[3:], starts), seal, (GLYPHS, GLYPHS))
            replay(packet[3:], starts, seal, scored, (0, False))
            maxima, matches = scored[0]
            outcomes.append(dict(training=(down, order, pair), schedule=schedule, offsets=offsets,
                                 max=maxima, exact=list(map(len, matches)), independent=independent))
    return outcomes


def law(index, pins, heldout, starts, seal, observed):
    seed = NULL_SEEDS[index]
    rng = random.Random(seed)
    panels = rank_indexed(heldout, starts)
    maxima = []
    for trial in range(399):
        inverse = tuple(random_inverses(pins, rng) for _ in range(2))
        scored = score_menu(panels, seal, inverse)
        maxima.append(max(values[1] for values, _ in scored))
        if trial < 12 or trial >= 387:
            replay(remapped(heldout, inverse), starts, seal, scored, (0, False))
    return dict(seed=seed, pins=sorted(pins), maxima=maxima,
                tail=(1 + sum(value >= observed for value in maxima)) / 400)


def read_seals():
    previous = json.loads((OUTPUT / 'movable.json').read_bytes())
    seals = {}
    for rotation, transpose in product(range(3), (False, True)):
        path = f'movable_seal_{rotation}{int(transpose)}.json'
        data = (OUTPUT / path).read_bytes()
        receipt = next(row['seal'] for row in previous['source'] if row['source_order'] == [rotation, transpose])
        assert receipt == {'path': path, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        parsed = json.loads(data)
        assert parsed['source_order'] == [rotation, transpose]
        menu = tuple((row['down'], tuple(row['order']), row['pair']) for row in parsed['sealed'])
        assert menu == MENU
        seals[rotation, transpose] = parsed['sealed']
    return seals


def main():
    began = time.monotonic()
    native = physical_cells(JSON.read_bytes())
    lengths = tuple(len(stream) - 1 for stream, _ in native)
    heldout = tuple(tuple(cell[3] for cell in stream[1:]) for stream, _ in native[3:])
    starts = tuple(native for _, native in native)
    positive = controls(lengths, starts)
    true_calls = sum(not row['independent'] and bool(row['exact'][1]) for row in positive)
    false_calls = sum(row['independent'] and bool(row['exact'][1]) for row in positive)
    fixed_calls = sum(not row['independent'] and row['schedule'][0][0] == row['schedule'][1][0]
                      and bool(row['exact'][0]) for row in positive)
    assert len(positive) == 48
    seals = read_seals()
    panels = rank_indexed(heldout, starts)
    scores = []
    for twist, seal in seals.items():
        result = score_menu(panels, seal, (GLYPHS, GLYPHS))
        replay(heldout, starts, seal, result, twist)
        scores.append(dict(source=twist, entries=result,
                           max=[max(value[case] for value, _ in result) for case in range(2)],
                           exact=[sum(len(matches[case]) for _, matches in result) for case in range(2)]))
    observed = scores[0]['max'][1]
    nulls = []
    if observed == (6, 12):
        pins = ({66}, {cell[3] for stream, _ in native for cell in stream[1:17]})
        nulls = [law(i, pin, heldout, starts, seals[0, False], observed) for i, pin in enumerate(pins)]
    signal = (true_calls >= 18 and false_calls <= 2 and fixed_calls == 12 and bool(nulls)
              and all(row['tail'] <= .05 for row in nulls) and observed > max(x['max'][1] for x in scores[1:]))
    save('rank_schedule.json', dict(seconds=time.monotonic() - began, control_seed=CONTROL_SEED,
                                    controls=positive, positive=true_calls, false=false_calls, fixed=fixed_calls,
                                    scores=scores, nulls=nulls, signal=signal))
    print(dict(seconds=time.monotonic() - began, plant=true_calls, false=false_calls, fixed=fixed_calls,
               scores=[(row['source'], row['max'], row['exact']) for row in scores], signal=signal))


if __name__ == '__main__':
    main()
