"""Run the frozen W170 cipher menu and the prefix-24 matched controls."""

import argparse
import csv
import hashlib
import json
import random
import re
import sys
import time
from collections import Counter
from itertools import product
from pathlib import Path

import plants
import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from corpus import NAMES as FULL_NAMES, triangles
from latin_homophonic_search import constrained_shuffle

NAMES = dict(zip(('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5'), FULL_NAMES))
CSV = ROOT / 'data/derived/trigrams.csv'
JSON = ROOT / 'data/derived/messages.json'
ATLAS = ROOT / 'notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md'
NOTE = ROOT / 'notes/work/WORK_W170.md'
RESULT = ROOT / 'results/work/W170'
GENERATED = ROOT / 'generated/work_W170/scratch'
SIZE = 83
PINS = tuple(map(int, '110011110100111100101001010110'))
HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ALPHABET = (HEAD + ''.join(chr(c) for c in range(32, 127) if chr(c) not in HEAD))[:SIZE]
KEYWORDS = ('HIISIANVIL', 'SUMMONPORTAL')
MENU = tuple(product(('zero', 'frame'), (0, 1), (1, -1)))
NULLS = 39
PREFIX = 24
SEED = 20261203170


def chart_pair(glyphs):
    ranks = range(SIZE)
    charts = []
    for keyword in KEYWORDS:
        permutation = tuple(dict.fromkeys([ALPHABET.index(letter) for letter in keyword] + list(ranks)))
        charts.append(tuple(glyphs[rank] for rank in permutation))
    return tuple(charts)


def clocks(length, frame, setting, extra=0):
    origin, assignment, step = setting
    phase = ((frame if origin == 'frame' else 0) + extra) % 30
    wheel = 0
    for _ in range(length):
        selected = PINS[phase] ^ assignment
        yield selected, wheel
        phase += 1
        if phase == 30:
            phase = 0
        wheel = (wheel + step) % SIZE


def decode(body, frame, setting, tables, extra=0):
    return ''.join(
        ALPHABET[(tables[chart][glyph] - wheel) % SIZE]
        for glyph, (chart, wheel) in zip(body, clocks(len(body), frame, setting, extra))
    )


def encode(plaintext, frame, setting, charts):
    ranks = {letter: rank for rank, letter in enumerate(ALPHABET)}
    return [frame] + [
        charts[chart][(ranks[letter] + wheel) % SIZE]
        for letter, (chart, wheel) in zip(plaintext, clocks(len(plaintext), frame, setting))
    ]


def inverse(charts):
    return tuple({glyph: i for i, glyph in enumerate(chart)} for chart in charts)


def plant_controls():
    glyphs = tuple(g for g in range(124) if g % 3 != 1)
    assert len(glyphs) == SIZE and len(plants.PAIRS) == len(MENU)
    assert ALPHABET == replay.ALPHABET and PINS == tuple(map(int, replay.PINS))
    charts = chart_pair(glyphs)
    assert charts == replay.chart_pair(glyphs)
    tables = inverse(charts)
    receipts = []
    for i, (setting, (clause, left, right)) in enumerate(zip(MENU, plants.PAIRS)):
        frames = (41 + i, 77 - i)
        starts = (len(left[0]), len(right[0]))
        assert starts[0] != starts[1]
        originals, encoded, wrong_texts, exact_per_body = [], [], [], []
        for frame, (head, tail) in zip(frames, (left, right)):
            text = head + clause + tail
            originals.append(text)
            assert len(text) >= 91
            raw = replay.encode(text, frame, setting, glyphs)
            encoded.append(raw[1:])
            exact = [j for j, candidate in enumerate(MENU) if decode(raw[1:], frame, candidate, tables) == text]
            assert i in exact
            assert encode(text, frame, setting, charts) == raw
            wrong = decode(raw[1:], frame, setting, tables, extra=1)
            assert wrong != text
            wrong_texts.append(wrong)
            exact_per_body.append([j + 1 for j in exact])
        ta, tb = starts
        wrong_matches = 0
        for k in range(len(clause)):
            a, b = ta + k, tb + k
            _, _, predicted = replay.predicted_arrow(encoded[0][a], a, b, *frames, setting, glyphs)
            assert predicted == encoded[1][b]
            _, _, wrong_prediction = replay.predicted_arrow(encoded[0][a], a, b, *frames, setting, glyphs, extra=1)
            wrong_equal = wrong_texts[0][a] == wrong_texts[1][b]
            assert wrong_equal == (wrong_prediction == encoded[1][b])
            wrong_matches += wrong_equal
        assert wrong_matches < len(clause)
        receipts.append({
            'setting': i + 1, 'frames': frames, 'lengths': list(map(len, originals)),
            'starts': starts, 'known_copy_length': len(clause), 'wrong_pin_copy_matches': wrong_matches,
            'wrong_pin_text_changes': [sum(a != b for a, b in zip(text, wrong))
                                       for text, wrong in zip(originals, wrong_texts)],
            'exact_menu_settings_by_body': exact_per_body,
        })
    return receipts


def read_csv():
    raw = {name: [] for name in NAMES}
    short_names = {name: short for short, name in NAMES.items()}
    with CSV.open(encoding='utf-8', newline='') as handle:
        for item in csv.DictReader(handle):
            body = raw[short_names[item['message']]]
            digit_string = item['digits_base5']
            assert int(item['index']) == len(body) and re.fullmatch('[0-4]{3}', digit_string)
            glyph = int(item['value'])
            assert glyph == int(digit_string, 5)
            body.append(glyph)
    return raw


def read_atlas():
    pattern = re.compile(r'^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \| ([-\d]+) \| (\d+) \| (\d+)/(\d+) \| (\d+) \|')
    rows = {}
    for line in ATLAS.read_text(encoding='utf-8').splitlines():
        match = pattern.match(line)
        if match is None:
            continue
        label, a, lo_a, hi_a, b, lo_b, hi_b, delta, length, distinct, repeats, literal = match.groups()
        lo_a, hi_a, lo_b, hi_b, delta, length, distinct, repeats, literal = map(
            int, (lo_a, hi_a, lo_b, hi_b, delta, length, distinct, repeats, literal)
        )
        assert hi_a - lo_a == hi_b - lo_b == length == distinct + repeats
        assert lo_b - lo_a == delta
        rows[label] = ((a, lo_a), (b, lo_b), length, distinct, literal)
    assert list(rows) == [f'P{i:02}' for i in range(1, 19)]
    return rows


def verify_atlas(rows, bodies):
    for (a, lo_a), (b, lo_b), length, distinct, literal in rows.values():
        left = bodies[a][lo_a:lo_a+length]
        right = bodies[b][lo_b:lo_b+length]
        assert len(left) == len(right) == length
        assert len(set(left)) == len(set(right)) == len(set(zip(left, right))) == distinct
        assert sum(x == y for x, y in zip(left, right)) == literal


def matched_null(bodies, rng):
    tails = [body[PREFIX:] for body in bodies.values()]
    seeds = []
    for _ in range(100):
        seeds.append(rng.getrandbits(64))
        shuffled, attempts = constrained_shuffle(tails, seeds[-1])
        if any(body[PREFIX-1] == tail[0] for body, tail in zip(bodies.values(), shuffled)):
            continue
        packet = {name: body[:PREFIX] + tail for (name, body), tail in zip(bodies.items(), shuffled)}
        assert all(candidate[:PREFIX] == bodies[name][:PREFIX]
                   and Counter(candidate) == Counter(bodies[name])
                   and all(x != y for x, y in zip(candidate, candidate[1:]))
                   for name, candidate in packet.items())
        return packet, {'drawn_seeds': seeds, 'accepted_tail_attempts': attempts}
    raise RuntimeError('No valid prefix-24 packet within the fixed attempt budget')


def arrow_counts(rows, bodies, frames, texts, setting, glyphs, keep_per_row):
    unique = {}
    by_row = {}
    for label, ((a, lo_a), (b, lo_b), length, _, _) in rows.items():
        outcomes = []
        arrow_classes = {}
        for k in range(length):
            ta, tb = lo_a + k, lo_b + k
            x, y = bodies[a][ta], bodies[b][tb]
            pin_a, pin_b, prediction = replay.predicted_arrow(x, ta, tb, frames[a], frames[b], setting, glyphs)
            match = texts[a][ta] == texts[b][tb]
            assert match == (prediction == y)
            outcome = (pin_a == pin_b, match)
            edge = ((a, ta), (b, tb))
            unique.setdefault(edge, outcome)
            assert outcome == unique[edge]
            outcomes.append(outcome)
            key = (pin_a, pin_b, x, y)
            if key in arrow_classes:
                assert arrow_classes[key] == match
            arrow_classes[key] = match
        by_row[label] = {
            'equal_pin': sum(same for same, _ in outcomes),
            'equal_pin_matches': sum(same and match for same, match in outcomes),
            'different_pin_matches': sum(not same and match for same, match in outcomes),
            'repeated_arrow_occurrences': length - len(arrow_classes),
        }
    counts = {
        'unique_edges': len(unique),
        'equal_pin_edges': sum(same for same, _ in unique.values()),
        'equal_pin_matches': sum(same and match for same, match in unique.values()),
        'different_pin_matches': sum(not same and match for same, match in unique.values()),
        'listed_matches': sum(row['equal_pin_matches'] + row['different_pin_matches'] for row in by_row.values()),
    }
    counts['matches'] = counts['equal_pin_matches'] + counts['different_pin_matches']
    if keep_per_row:
        counts['by_row'] = by_row
    return counts


def run_menu(bodies, frames, raw, rows, glyphs, eye=False):
    charts = chart_pair(glyphs)
    assert charts == replay.chart_pair(glyphs)
    tables = inverse(charts)
    output = []
    for setting in MENU:
        texts = {name: decode(body, frames[name], setting, tables) for name, body in bodies.items()}
        for name, text in texts.items():
            assert encode(text, frames[name], setting, charts) == raw[name]
            assert replay.encode(text, frames[name], setting, glyphs) == raw[name]
        ordinary_letters = sum(char in HEAD[:-1] for text in texts.values() for char in text)
        output.append({'ordinary_letters': ordinary_letters, 'texts': texts,
                       'atlas': arrow_counts(rows, bodies, frames, texts, setting, glyphs, eye)})
    return output


def write(path, data):
    blob = (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    return {'path': str(path.relative_to(ROOT)), 'bytes': len(blob), 'sha256': hashlib.sha256(blob).hexdigest()}


def file_pin(path):
    blob = path.read_bytes()
    return {'path': str(path.relative_to(ROOT)), 'bytes': len(blob), 'sha256': hashlib.sha256(blob).hexdigest()}


def main(validate_only):
    start = time.perf_counter()
    protocol = NOTE.read_text(encoding='utf-8').split('## Test as fixed before running\n')[1].split('## What was run\n')[0]
    validated_plants = plant_controls()
    if validate_only:
        print(json.dumps(validated_plants, ensure_ascii=False, indent=2))
        return
    raw = read_csv()
    assert raw == replay.physical_streams(JSON, NAMES, triangles)
    frames = {name: stream[0] for name, stream in raw.items()}
    bodies = {name: stream[1:] for name, stream in raw.items()}
    assert all(body[0] == 66 and all(a != b for a, b in zip(body, body[1:])) for body in bodies.values())
    glyphs = tuple(sorted({glyph for body in bodies.values() for glyph in body}))
    assert len(glyphs) == SIZE
    rows = read_atlas()
    verify_atlas(rows, bodies)

    eyes = run_menu(bodies, frames, raw, rows, glyphs, eye=True)
    rng = random.Random(SEED)
    null_receipts, selected = [], {}
    for i in range(1, NULLS + 1):
        packet, metadata = matched_null(bodies, rng)
        null_raw = {name: [frames[name]] + body for name, body in packet.items()}
        controls = run_menu(packet, frames, null_raw, rows, glyphs)
        null_receipts.append({'replicate': i, **metadata, 'settings': [
            {'ordinary_letters': row['ordinary_letters'], 'atlas': row['atlas']} for row in controls
        ]})
        for j, (setting, row) in enumerate(zip(MENU, controls), 1):
            assignment = setting[1]
            comparison = (row['ordinary_letters'], -j, -i)
            if assignment not in selected or comparison > selected[assignment][0]:
                selected[assignment] = (comparison, {'replicate': i, 'setting': j, **row})

    selected = {assignment: row for assignment, (_, row) in selected.items()}
    manifest = write(GENERATED / 'review_outputs.json', {'eyes': eyes, 'selected_nulls': selected})
    peaks = [max(row['atlas']['matches'] for row in null['settings']) for null in null_receipts]
    eye_peak = max(row['atlas']['matches'] for row in eyes)
    receipt = {
        'command': 'python3 -B scripts/work/W170/trial.py',
        'python': sys.version.split()[0], 'protocol_sha256': hashlib.sha256(protocol.encode()).hexdigest(),
        'inputs': [file_pin(path) for path in (CSV, JSON, ATLAS)],
        'frames': frames, 'lengths': {name: len(body) for name, body in bodies.items()},
        'menu': MENU, 'pins': ''.join(map(str, PINS)), 'alphabet': ALPHABET, 'keywords': KEYWORDS,
        'sorted_glyphs': glyphs, 'charts': chart_pair(glyphs), 'plants': validated_plants,
        'eye_settings': [{k: v for k, v in row.items() if k != 'texts'} for row in eyes],
        'null_seed': SEED, 'null_packets': null_receipts,
        'selected_nulls': {assignment: {k: v for k, v in row.items() if k != 'texts'}
                           for assignment, row in selected.items()},
        'atlas_menu_max': {'eyes': eye_peak, 'nulls': peaks, 'inclusive_tail_num': 1 + sum(x >= eye_peak for x in peaks),
                           'inclusive_tail_den': len(peaks) + 1},
        'review_outputs': manifest, 'elapsed_seconds': time.perf_counter() - start,
    }
    write(RESULT / 'receipt.json', receipt)
    print(json.dumps({key: receipt[key] for key in ('frames', 'lengths', 'atlas_menu_max', 'elapsed_seconds')}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--validate-only', action='store_true')
    main(parser.parse_args().validate_only)
