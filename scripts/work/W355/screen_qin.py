#!/usr/bin/env python3
"""W355 fixed Qin crib slots, scored with a sealed first-triplet chart."""

import csv
import hashlib
import io
import json
import random
import sys
import time
from collections import Counter
from itertools import permutations, product
from pathlib import Path

from replay_qin import NAMES, SHORT_NAMES, check_scan, physical_cells

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / 'results/work/W355'
CSV = ROOT / 'data/derived/trigrams.csv'
JSON = ROOT / 'data/derived/messages.json'
CONTROL_SEED = 2026120535501
SHUFFLE_SEED = 2026120535502
SHUFFLES = 399
MENU = tuple(product(('syllable', 'letter'), ('GAO', 'WEI'), ('body1', 'native24'),
                     permutations(range(3))))
GLYPHS = tuple(range(83))
CHART_GLYPHS = tuple(glyph for glyph in GLYPHS if glyph != 66)


def save(name, value):
    path = OUTPUT / name
    data = (json.dumps(value, indent=2, ensure_ascii=False) + '\n').encode()
    assert len(data) < 1024**2
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def load_csv(raw):
    panels = {name: [] for name in NAMES}
    for record in csv.DictReader(io.StringIO(raw.decode())):
        cells = panels[record['message']]
        assert int(record['index']) == len(cells)
        digits = record['digits_base5']
        glyph = int(record['value'])
        assert len(digits) == 3 and all(digit in '01234' for digit in digits)
        assert int(digits, 5) == glyph
        cells.append((int(record['row_pair']), record['type'], digits, glyph))
    stream = tuple(tuple(panels[name]) for name in NAMES)
    starts = tuple(tuple(i - 1 for i in range(1, len(cells)) if cells[i][0] != cells[i - 1][0])
                   for cells in stream)
    return stream, starts


def form_tokens(unit, down):
    forms = (('GAN', 'YAN', 'ZHI'), ('GAN', 'GAO'), (down,))
    return forms if unit == 'syllable' else tuple(tuple(''.join(form)) for form in forms)


def placements(body_pair_starts, declaration):
    unit, down, anchor, order = declaration
    tokens = form_tokens(unit, down)
    starts = ((1,) * 9 if anchor == 'body1' else
              tuple(next(start for start in row if start >= 24) for row in body_pair_starts))
    return tuple((start, tokens[order[index % 3]]) for index, start in enumerate(starts))


def observations(bodies, placement):
    for cells, (start, tokens) in zip(bodies, placement):
        assert start + len(tokens) <= len(cells)
        yield from zip(tokens, cells[start:start + len(tokens)])


def training_chart(first, places):
    forward, inverse = {}, {}
    for token, glyph in observations(first, places[:3]):
        if forward.setdefault(token, glyph) != glyph or inverse.setdefault(glyph, token) != token:
            return None
    return tuple(sorted(forward.items()))


def seal(first, body_pair_starts):
    assert len(first) == 3
    return tuple(training_chart(first, placements(body_pair_starts, decl)) for decl in MENU)


def decide(heldout, body_pair_starts, sealed):
    assert len(heldout) == 6 and len(sealed) == len(MENU)
    rows = []
    for declaration, frozen in zip(MENU, sealed):
        unit, down, anchor, order = declaration
        places = placements(body_pair_starts, declaration)
        row = dict(unit=unit, down=down, anchor=anchor, order=order,
                   starts=tuple(start for start, _ in places), chart=frozen, hits=None,
                   score=0, call=False)
        if frozen is not None:
            chart = dict(frozen)
            hits = []
            for offset in (0, 3):
                supplied = tuple(observations(heldout[offset:offset + 3], places[3 + offset:6 + offset]))
                assert sum(token in chart for token, _ in supplied) == len(supplied) >= 4
                hits.append(sum(chart[token] == glyph for token, glyph in supplied))
            score = min(hits) * (3 if unit == 'syllable' else 1)
            row.update(hits=hits, score=score, call=score == 18)
        rows.append(row)
    return rows


def ensure_no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def plants(lengths, starts, declaration, rng, independent):
    places = placements(starts, declaration)
    symbols = sorted({token for _, tokens in places for token in tokens})
    charts = [dict(zip(symbols, rng.sample(CHART_GLYPHS, len(symbols))))
              for _ in range(3 if independent else 1)]
    packet = []
    covered = 0
    for panel, (length, (start, tokens)) in enumerate(zip(lengths, places)):
        body = [66] + [None] * (length - 1)
        chart = charts[panel // 3] if independent else charts[0]
        body[start:start + len(tokens)] = [chart[token] for token in tokens]
        for index in range(1, len(body)):
            if body[index] is None:
                previous = body[index - 1]
                following = body[index + 1] if index + 1 < len(body) else None
                body[index] = rng.choice([glyph for glyph in GLYPHS if glyph not in (previous, following)])
        assert body[0] == 66 and len(body) == length and ensure_no_doubles(body)
        inverse = {glyph: token for token, glyph in chart.items()}
        assert tuple(map(inverse.__getitem__, body[start:start + len(tokens)])) == tokens
        covered += len(tokens)
        packet.append(tuple(body))
    return tuple(packet), charts, covered


def shuffled(bodies, rng):
    packet, attempts = [], []
    for body in bodies:
        for proposal in range(1, 100_001):
            tail = list(body[1:])
            rng.shuffle(tail)
            candidate = (body[0], *tail)
            if ensure_no_doubles(candidate):
                assert Counter(candidate) == Counter(body)
                packet.append(candidate)
                attempts.append(proposal)
                break
        else:
            raise RuntimeError('UNKNOWN: histogram/no-double null rejection cap exhausted')
    return tuple(packet), attempts


def scan_and_check(bodies, starts):
    frozen = seal(bodies[:3], starts)
    rows = decide(bodies[3:], starts, frozen)
    check_scan(bodies, starts, rows)
    return rows


def call_indices(rows):
    return [index for index, row in enumerate(rows) if row['call']]


def max_score(rows):
    return max(row['score'] for row in rows)


def control_runs(lengths, starts):
    rng = random.Random(CONTROL_SEED)
    outcomes = []
    for index, declaration in enumerate(MENU):
        unit, down, anchor, order = declaration
        inversions = sum(order[i] > order[j] for i in range(3) for j in range(i + 1, 3))
        factor_sum = (unit == 'letter') + (down == 'WEI') + (anchor == 'native24')
        if inversions % 2 != factor_sum % 2:
            continue
        for independent in (False, True):
            packet, charts, covered = plants(lengths, starts, declaration, rng, independent)
            rows = scan_and_check(packet, starts)
            selected = rows[index]
            supplied = tuple(sorted(charts[0].items()))
            assert selected['chart'] == supplied
            witnesses = 0
            actual_starts = selected['starts']
            for panel, (body, start) in enumerate(zip(packet, actual_starts)):
                form = form_tokens(selected['unit'], selected['down'])[selected['order'][panel % 3]]
                chart = charts[panel // 3] if independent else charts[0]
                forward = tuple(chart[token] for token in form)
                assert body[start:start + len(form)] == forward
                witnesses += len(forward)
            assert witnesses == covered
            outcomes.append(dict(menu_index=index, independent=independent,
                                 true_geometry_call=selected['call'], training_chart=supplied,
                                 supplied_charts=charts, replayed_cells=covered,
                                 hits=selected['hits'], menu_calls=call_indices(rows),
                                 maximum=max_score(rows)))
    assert len(outcomes) == 48
    return outcomes


def main():
    started = time.monotonic()
    csv_raw = CSV.read_bytes()
    json_raw = JSON.read_bytes()
    cells, starts = load_csv(csv_raw)
    rebuild = physical_cells(json_raw)
    assert tuple(zip(cells, starts)) == rebuild
    bodies = tuple(tuple(cell[3] for cell in stream[1:]) for stream in cells)
    physical_bodies = tuple(tuple(cell[3] for cell in stream[1:]) for stream, _ in rebuild)
    lengths = tuple(map(len, bodies))
    assert sum(lengths) == 1027 and set().union(*map(set, bodies)) == set(GLYPHS)
    assert all(body[0] == 66 and ensure_no_doubles(body) for body in bodies)

    # Persist the first-triplet charts before taking any held-out observations.
    charts = seal(bodies[:3], starts)
    seal_hash = save('training_seal.json', dict(training=SHORT_NAMES[:3], menu=MENU, charts=charts))
    sealed = json.loads((OUTPUT / 'training_seal.json').read_bytes())['charts']
    actual = decide(bodies[3:], starts, sealed)
    conflicts = check_scan(physical_bodies, tuple(item[1] for item in rebuild), actual)
    for row, failure in zip(actual, conflicts):
        row['training_conflict'] = failure

    controls = control_runs(lengths, starts)
    positives = sum(row['true_geometry_call'] for row in controls if not row['independent'])
    false_calls = sum(row['true_geometry_call'] for row in controls if row['independent'])
    rng = random.Random(SHUFFLE_SEED)
    maxima, null_calls, proposal_counter = [], [], Counter()
    for _ in range(SHUFFLES):
        packet, attempts = shuffled(bodies, rng)
        rows = scan_and_check(packet, starts)
        maxima.append(max_score(rows))
        null_calls.append(call_indices(rows))
        proposal_counter.update(attempts)
    observed = max_score(actual)
    exceedances = sum(score >= observed for score in maxima)
    p = (1 + exceedances) / (1 + SHUFFLES)
    if positives < 18 or false_calls > 2:
        verdict = 'UNCLEAR'
    elif not call_indices(actual):
        verdict = 'NOTHING'
    else:
        verdict = 'SIGNAL' if p <= .05 else 'UNCLEAR'
    receipt = dict(
        verdict=verdict, python=sys.version.split()[0], seconds=time.monotonic() - started,
        input_hashes={str(path.relative_to(ROOT)): hashlib.sha256(raw).hexdigest()
                      for path, raw in ((CSV, csv_raw), (JSON, json_raw))},
        lengths=dict(zip(SHORT_NAMES, lengths)), native_pair_starts=dict(zip(SHORT_NAMES, starts)),
        physical_cells=sum(map(len, cells)), physical_eyes=3 * sum(map(len, cells)),
        training_seal_sha256=seal_hash, eye_rows=actual, eye_max=observed,
        eye_calls=call_indices(actual), control_seed=CONTROL_SEED, controls=controls,
        positives=positives, false_calls=false_calls, shuffle_seed=SHUFFLE_SEED,
        shuffle_attempt_histogram=sorted(proposal_counter.items()), shuffle_maxima=maxima,
        shuffle_calls=null_calls, inclusive_tail_numerator=1 + exceedances,
        inclusive_tail_denominator=1 + SHUFFLES, inclusive_tail=p,
    )
    save('screen.json', receipt)
    print(json.dumps({key: receipt[key] for key in ('verdict', 'seconds', 'eye_max', 'eye_calls',
                                                    'positives', 'false_calls', 'inclusive_tail')}, indent=2))


if __name__ == '__main__':
    main()
