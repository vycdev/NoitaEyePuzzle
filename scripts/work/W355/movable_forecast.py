#!/usr/bin/env python3
"""W355 Follow-up 2: sealed syllable charts with unknown per-panel formula offsets."""

import hashlib
import json
import random
import time
from collections import Counter
from itertools import permutations, product

from alignment_rescue import bounds, generate_plant, pattern
from replay_qin import literals, physical_cells
from screen_qin import GLYPHS, JSON, OUTPUT, ensure_no_doubles, save

MENU = tuple(product(('GAO', 'WEI'), permutations(range(3)), (0, 1)))
CONTROL_SEED = 2026120535504
NULL_SEEDS = (2026120535505, 2026120535506)
TRIALS = 399


def moved_forms(down, source_order):
    rotation, reverse = source_order
    up, peer, short = literals('syllable', down)
    return up[rotation:] + up[:rotation], peer[::-1] if reverse else peer, short


def windows(body, native, row_pair, length):
    lower, upper = bounds(native, row_pair)
    return tuple(body[position:position + length] for position in range(lower, upper - length + 1))


def training_declaration(first, starts, declaration, source_order):
    down, order, row_pair = declaration
    forms = moved_forms(down, source_order)
    tokens = tuple(sorted(set().union(*map(set, forms))))
    ranked = tuple(tuple(tokens.index(token) for token in forms[rank]) for rank in order)
    reads = [windows(body, native, row_pair, len(form))
             for body, native, form in zip(first, starts[:3], ranked)]
    flattened = sum(ranked, ())
    first_positions = tuple(flattened.index(symbol) for symbol in range(len(tokens)))
    forecasts = {}
    for (a, x), (b, y), (c, z) in product(*(enumerate(read) for read in reads)):
        glyphs = x + y + z
        chart = tuple(glyphs[location] for location in first_positions)
        if len(set(chart)) == len(chart) and all(glyph == chart[symbol] for glyph, symbol in zip(glyphs, flattened)):
            forecasts.setdefault(chart, (a, b, c))
    return dict(order=order, pair=row_pair, down=down, tokens=tokens, ranked=ranked,
                charts=tuple(sorted(forecasts.items())))


def freeze(first, starts, source_order):
    assert len(first) == 3
    return tuple(training_declaration(first, starts, declaration, source_order) for declaration in MENU)


def persist(source_order, frozen):
    rotation, reverse = source_order
    name = f'movable_seal_{rotation}{int(reverse)}.json'
    data = (json.dumps(dict(source_order=source_order, sealed=frozen), separators=(',', ':')) + '\n').encode()
    assert len(data) < 1024**2
    (OUTPUT / name).write_bytes(data)
    return dict(path=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


class WindowIndex:
    def __init__(self, spans):
        self.full = {}
        for offset, span in enumerate(spans):
            self.full.setdefault(span, offset)
        length = len(spans[0])
        self.single = tuple({span[i] for span in spans} for i in range(length))
        self.pair = (({span[:2] for span in spans}, {span[::2] for span in spans}, {span[1:] for span in spans})
                     if length == 3 else ())

    def hits(self, expected):
        if expected in self.full:
            return len(expected)
        if self.pair and (expected[:2] in self.pair[0] or expected[::2] in self.pair[1] or expected[1:] in self.pair[2]):
            return 2
        return int(any(glyph in labels for glyph, labels in zip(expected, self.single)))


def setup(heldout, starts):
    assert len(heldout) == 6
    return tuple({(row_pair, length): WindowIndex(windows(body, native, row_pair, length))
                  for row_pair, length in product((0, 1), (1, 2, 3))}
                 for body, native in zip(heldout, starts[3:]))


def forecast(indexed, frozen, inverse):
    scores = []
    for row in frozen:
        ranked = row['ranked']
        panel_indices = tuple(body[row['pair'], len(ranked[slot % 3])] for slot, body in enumerate(indexed))
        best, exact = (0, 0), []
        for chart, first_offsets in row['charts']:
            expected = [[tuple(mapping[chart[symbol]] for symbol in form) for form in ranked]
                        for mapping in inverse]
            panel_hits = [lookup.hits(expected[slot // 3][slot % 3]) for slot, lookup in enumerate(panel_indices)]
            total = sum(panel_hits)
            score = (min(sum(panel_hits[:3]), sum(panel_hits[3:])), total)
            best = max(best, score)
            if score == (6, 12):
                offsets = tuple(lookup.full[expected[slot // 3][slot % 3]]
                                for slot, lookup in enumerate(panel_indices))
                exact.append((chart, first_offsets, offsets))
        scores.append((best, exact))
    return scores


def naive_menu(first, starts, source_order, menu):
    """Independent chart census using equality partitions of complete training triples."""
    result = []
    rotation, reverse = source_order
    for down, order, pair in menu:
        upward = ('GAN', 'YAN', 'ZHI')
        peer = ('GAO', 'GAN') if reverse else ('GAN', 'GAO')
        texts = (tuple(upward[(index + rotation) % 3] for index in range(3)), peer, (down,))
        ordered = tuple(texts[rank] for rank in order)
        joined = tuple(token for text in ordered for token in text)
        signature = pattern(joined)
        panel_samples = []
        for panel, native, text in zip(first, starts, ordered):
            lower, upper = native[:2] if pair else (1, native[0])
            panel_samples.append(tuple(tuple(panel[offset:offset + len(text)])
                                       for offset in range(lower, upper + 1 - len(text))))
        charts = set()
        for a, b, c in product(*panel_samples):
            glyphs = a + b + c
            if pattern(glyphs) == signature:
                charts.add(tuple(sorted(set(zip(joined, glyphs)))))
        result.append((pair, ordered, sorted(charts)))
    return result


def naive_scores(heldout, starts, menu):
    """Count positional agreements by scanning complete windows without projections."""
    scores, exact_counts = [], []
    for pair, ordered, charts in menu:
        candidates = []
        for slot, (body, native) in enumerate(zip(heldout, starts[3:])):
            length = len(ordered[slot % 3])
            lower, upper = native[:2] if pair else (1, native[0])
            candidates.append(tuple(body[index:index + length] for index in range(lower, upper + 1 - length)))
        best, exact = (0, 0), 0
        for assignments in charts:
            name = dict(assignments)
            expected = [tuple(name[token] for token in word) for word in ordered]
            panel_hits = []
            for slot, available in enumerate(candidates):
                predicted = expected[slot % 3]
                panel_hits.append(max(sum(a == b for a, b in zip(predicted, chunk)) for chunk in available))
            best = max(best, (min(sum(panel_hits[:3]), sum(panel_hits[3:])), sum(panel_hits)))
            exact += sum(panel_hits) == 12
        scores.append(best)
        exact_counts.append(exact)
    return list(zip(scores, exact_counts))


def check_forecasts(heldout, starts, frozen, fast_scores, oracle):
    assert len(frozen) == len(oracle) == len(fast_scores)
    assert [(score, len(exact)) for score, exact in fast_scores] == naive_scores(heldout, starts, oracle)
    for row, (_, _, charts) in zip(frozen, oracle):
        assert {tuple(zip(row['tokens'], glyphs)) for glyphs, _ in row['charts']} == set(charts)


def exact_replay(bodies, starts, sealed, scores):
    matches = 0
    for entry, (_, exact) in zip(sealed, scores):
        for chart, first, heldout in exact:
            for index, (body, native, offset) in enumerate(zip(bodies, starts, first + heldout)):
                place = bounds(native, entry['pair'])[0] + offset
                predicted = [chart[token] for token in entry['ranked'][index % 3]]
                assert list(body[place:place + len(predicted)]) == predicted
                matches += len(predicted)
    return matches


def control_runs(lengths, starts):
    rng = random.Random(CONTROL_SEED)
    outcomes = []
    for declaration in MENU:
        down, order, row_pair = declaration
        rank_forms = moved_forms(down, (0, False))
        forms = tuple(rank_forms[rank] for rank in order)
        limit = min(upper - lower - len(forms[i % 3]) + 1 for i, native in enumerate(starts)
                    for lower, upper in (bounds(native, row_pair),))
        offsets = rng.sample(range(limit), 9)
        for independent in (False, True):
            bodies = generate_plant(lengths, starts, forms, row_pair, offsets, rng, independent)
            trained = training_declaration(bodies[:3], starts, declaration, (0, False))
            prediction = forecast(setup(bodies[3:], starts), (trained,), (GLYPHS, GLYPHS))
            oracle = naive_menu(bodies[:3], starts, (0, False), (declaration,))
            check_forecasts(bodies[3:], starts, (trained,), prediction, oracle)
            replayed = exact_replay(bodies, starts, (trained,), prediction)
            score, exact = prediction[0]
            outcomes.append(dict(menu=declaration, independent=independent, offsets=offsets,
                                 score=score, exact=len(exact), replayed_cells=replayed))
    return outcomes


def random_inverses(fixed, rng):
    free = sorted(set(GLYPHS) - set(fixed))
    permuted = free.copy()
    rng.shuffle(permuted)
    inverse = list(GLYPHS)
    for old, new in zip(free, permuted):
        inverse[new] = old
    return tuple(inverse)


def remapped(bodies, inverses):
    forward = [{original: glyph for glyph, original in enumerate(inverse)} for inverse in inverses]
    result = tuple(tuple(forward[index // 3][glyph] for glyph in body) for index, body in enumerate(bodies))
    assert all(body[0] == 66 and ensure_no_doubles(body) for body in result)
    return result


def null_runs(indexed, heldout, starts, frozen, oracle, pinned, seed, eye_max):
    rng = random.Random(seed)
    maxima = []
    checked = 0
    for replica in range(TRIALS):
        inverses = tuple(random_inverses(pinned, rng) for _ in range(2))
        scores = forecast(indexed, frozen, inverses)
        maximum = max(score for score, _ in scores)
        maxima.append(maximum)
        if replica < 12 or replica >= TRIALS - 12:
            check_forecasts(remapped(heldout, inverses), starts, frozen, scores, oracle)
            checked += 1
    at_least = sum(null >= eye_max for null in maxima)
    return dict(seed=seed, pinned=sorted(pinned), maxima=maxima, independent_replays=checked,
                inclusive_numerator=1 + at_least, denominator=1 + TRIALS,
                inclusive_tail=(1 + at_least) / (1 + TRIALS))


def main():
    began = time.monotonic()
    native = physical_cells(JSON.read_bytes())
    bodies = tuple(tuple(cell[3] for cell in stream[1:]) for stream, _ in native)
    starts = tuple(seams for _, seams in native)
    controls = control_runs(tuple(map(len, bodies)), starts)
    true_calls = sum(bool(row['exact']) and not row['independent'] for row in controls)
    false_calls = sum(bool(row['exact']) and row['independent'] for row in controls)

    seals = {twist: freeze(bodies[:3], starts, twist) for twist in product(range(3), (False, True))}
    audit = {twist: persist(twist, frozen) for twist, frozen in seals.items()}
    heldout = bodies[3:]
    indexed = setup(heldout, starts)
    recaps = []
    canonical_oracle = None
    for twist, frozen in seals.items():
        oracle = naive_menu(bodies[:3], starts, twist, MENU)
        scored = forecast(indexed, frozen, (GLYPHS, GLYPHS))
        check_forecasts(heldout, starts, frozen, scored, oracle)
        replayed = exact_replay(bodies, starts, frozen, scored)
        if twist == (0, False):
            canonical_oracle = oracle
        recaps.append(dict(source_order=twist, seal=audit[twist], replayed_cells=replayed,
                           training=[len(row['charts']) for row in frozen],
                           scores=scored, maximum=max(score for score, _ in scored)))
    observed = recaps[0]['maximum']
    frozen = seals[(0, False)]
    pins = ({66}, {glyph for body in bodies for glyph in body[:16]})
    nulls = [null_runs(indexed, heldout, starts, frozen, canonical_oracle, pinned, seed, observed)
             for pinned, seed in zip(pins, NULL_SEEDS)]
    eligible = (true_calls >= 18 and false_calls <= 2 and observed == (6, 12)
                and all(null['inclusive_tail'] <= .05 for null in nulls)
                and observed > max(row['maximum'] for row in recaps[1:]))
    save('movable.json', dict(seconds=time.monotonic() - began, menu=MENU, controls=controls,
                             positive=true_calls, false=false_calls, control_seed=CONTROL_SEED,
                             source=recaps, conditional_nulls=nulls, signal=eligible))
    print(dict(seconds=time.monotonic() - began, positive=true_calls, false=false_calls,
               maxima=[row['maximum'] for row in recaps], pins=list(map(len, pins)),
               nulls=[(Counter(law['maxima']), law['inclusive_tail']) for law in nulls], signal=eligible))


if __name__ == '__main__':
    main()
