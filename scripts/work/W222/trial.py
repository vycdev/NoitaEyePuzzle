"""Run the W222 literal swap menu, supplied-key plants and matched controls."""

import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter
from itertools import groupby, product
from pathlib import Path

import replay

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from corpus import NAMES, triangles
from latin_homophonic_search import constrained_shuffle

sys.path.insert(0, str(ROOT / 'scripts/work/W170'))
from plants import PAIRS

OUT = ROOT / 'generated/work_W222/scratch'
RECEIPTS = ROOT / 'results/work/W222'
MESSAGES = ROOT / 'data/derived/messages.json'
TRIGRAMS = ROOT / 'data/derived/trigrams.csv'
SHORT_NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
KEYWORDS = ('HIISIANVIL', 'SUMMONPORTAL')
RESETS = ('body', 'row')
MASKS = ('original', 'zero', 'complement')
MENU = tuple(product(MASKS, KEYWORDS, RESETS))
PINS = tuple(map(int, '110011110100111100101001010110'))
SIZE = 83
HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ALPHABET = (HEAD + ''.join(chr(i) for i in range(32, 127) if chr(i) not in HEAD))[:SIZE]
PREFIX = 24
SEED = 20261203222
NULLS = 39


def physical_plan(row_ids):
    pairs, singletons = [], []
    for _, indices in groupby(range(len(row_ids)), key=row_ids.__getitem__):
        row = tuple(indices)
        for index, (first, second) in enumerate(zip(row[::2], row[1::2])):
            pairs.append((first, second, len(pairs), index))
        if len(row) % 2:
            singletons.append(row[-1])
    return tuple(pairs), tuple(singletons)


def undo_swaps(body, pairs, reset, mask):
    result = list(body)
    for first, second, body_pair, row_pair in pairs:
        bit = PINS[(body_pair if reset == 'body' else row_pair) % len(PINS)]
        swap = bit if mask == 'original' else mask == 'complement' and not bit
        if swap:
            result[first], result[second] = result[second], result[first]
    return result


def decode(body, pairs, setting, inventory):
    mask, keyword, reset = setting
    order = dict.fromkeys([ALPHABET.index(letter) for letter in keyword] + list(range(SIZE)))
    inverse = {inventory[rank]: index for index, rank in enumerate(order)}
    logical = undo_swaps(body, pairs, reset, mask)
    return ''.join(ALPHABET[(inverse[glyph] - t) % SIZE] for t, glyph in enumerate(logical))


def crosscheck_plan(raw, rows, stencil):
    pairs, singletons = physical_plan([item['row_pair'] for item in raw[1:]])
    assert (pairs, singletons) == replay.plan(stencil)
    for first, second, _, _ in pairs:
        left, right = raw[first + 1], raw[second + 1]
        assert left['row_pair'] == right['row_pair'] and right['index'] == left['index'] + 1
        assert tuple(map(tuple, left['coordinates'])) == stencil[first + 1].coordinates
        assert tuple(map(tuple, right['coordinates'])) == stencil[second + 1].coordinates
    assert sorted([i for pair in pairs for i in pair[:2]] + list(singletons)) == list(range(len(raw) - 1))
    assert replay.scatter([t['value'] for t in raw], stencil) == rows
    return pairs, singletons


def read_eyes():
    csv_rows = {name: [] for name in NAMES}
    with TRIGRAMS.open(encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle):
            rows = csv_rows[row['message']]
            assert int(row['index']) == len(rows)
            rows.append((int(row['row_pair']), row['type'], row['digits_base5'], int(row['value'])))
    messages = json.loads(MESSAGES.read_text(encoding='utf-8'))['messages']
    assert list(messages) == NAMES
    eyes = {}
    for short, name in zip(SHORT_NAMES, NAMES):
        message = messages[name]
        rows = message['rows']
        assert ''.join(''.join(map(str, line)) + '5' for line in rows) == message['rendered_stream']
        physical = triangles(rows)
        stencil = replay.reconstruct(rows)
        assert physical == message['trigrams'] and len(physical) == len(stencil)
        assert [t['value'] for t in physical] == message['values']
        assert [t.value for t in stencil] == message['values']
        for obj, slot in zip(physical, stencil):
            assert tuple(map(tuple, obj['coordinates'])) == slot.coordinates
            assert tuple(obj['digits']) == slot.digits
        assert csv_rows[name] == [(t.row_pair, t.direction, ''.join(map(str, t.digits)), t.value)
                                  for t in stencil]
        pairs, singletons = crosscheck_plan(physical, rows, stencil)
        frame, *body = message['values']
        assert body[0] == 66 and all(a != b for a, b in zip(body, body[1:]))
        eyes[short] = {'frame': frame, 'body': body, 'stencil': stencil, 'rows': rows,
                       'pairs': pairs, 'singletons': singletons}
    return eyes


def qualification():
    inventory = tuple(g for g in range(124) if g % 3 != 1)
    assert len(inventory) == SIZE and ALPHABET == replay.ALPHABET
    assert PINS == tuple(map(int, replay.PINS))
    lines = (' BY EVENING THE WHOLE STORY HAD BEEN WRITTEN DOWN IN THE BOOK.',
             ' ILLALLA KOKO TARINA OLI KIRJOITETTU MUISTIIN VANHAAN KIRJAAN.')
    receipts = []
    for pair_index, (clause, *legs) in enumerate(PAIRS[:6]):
        for leg, (prefix, suffix) in enumerate(legs):
            plant_index = 2 * pair_index + leg
            setting_index, shape = plant_index % 4, plant_index // 4
            mask, keyword, reset = MENU[setting_index]
            text = prefix + clause + suffix + lines[pair_index % 2]
            frame = 100 + plant_index
            widths = [124 + shape, 7 + 2 * shape, 1]
            widths.append(1 + len(text) - sum(widths))
            assert min(widths) > 0 and (widths[0] - 1) // 2 >= 61
            blank = replay.reconstruct(replay.layout(widths))
            expected_pairs, _ = replay.plan(blank)
            encoded = replay.encode(text, frame, keyword, reset, mask, inventory, expected_pairs)
            rows = replay.scatter(encoded, blank)
            physical, stencil = triangles(rows), replay.reconstruct(rows)
            assert [obj['value'] for obj in physical] == encoded == [t.value for t in stencil]
            pairs, singletons = crosscheck_plan(physical, rows, stencil)
            assert pairs == expected_pairs and singletons
            decoded = [decode(encoded[1:], pairs, candidate, inventory) for candidate in MENU]
            matches = [i + 1 for i, candidate in enumerate(decoded) if candidate == text]
            assert matches == [setting_index + 1], (plant_index + 1, matches)
            rebuilt = replay.encode(decoded[setting_index], frame, keyword, reset, mask, inventory, pairs)
            assert rebuilt == encoded and replay.scatter(rebuilt, stencil) == rows
            receipts.append({'plant': plant_index + 1, 'setting': setting_index + 1,
                             'language': ('EN', 'FI')[pair_index % 2], 'length': len(text),
                             'frame': frame, 'raw_row_widths': widths, 'pairs': len(pairs),
                             'singletons': list(singletons), 'exact_settings': matches})
    return receipts


def matched_null(bodies, rng):
    tails = [body[PREFIX:] for body in bodies]
    seeds = []
    for _ in range(100):
        seeds.append(rng.getrandbits(64))
        shuffled, attempts = constrained_shuffle(tails, seeds[-1])
        if any(body[PREFIX - 1] == tail[0] for body, tail in zip(bodies, shuffled)):
            continue
        null = [body[:PREFIX] + tail for body, tail in zip(bodies, shuffled)]
        for observed, candidate in zip(bodies, null):
            assert candidate[:PREFIX] == observed[:PREFIX] and Counter(candidate) == Counter(observed)
            assert all(a != b for a, b in zip(candidate, candidate[1:]))
        return null, {'drawn_seeds': seeds, 'accepted_tail_attempts': attempts}
    raise RuntimeError('No valid prefix-24 packet within the declared attempt cap')


def apply_menu(bodies, eyes, inventory, expected_rows):
    output = []
    for setting in MENU:
        mask, keyword, reset = setting
        packet = []
        for body, details, rows in zip(bodies, eyes.values(), expected_rows):
            text = decode(body, details['pairs'], setting, inventory)
            raw = replay.encode(text, details['frame'], keyword, reset, mask, inventory, details['pairs'])
            assert raw == [details['frame']] + body
            assert replay.scatter(raw, details['stencil']) == rows
            packet.append(text)
        output.append(packet)
    return output


def metrics(packet):
    return {'ordinary': sum(c in HEAD for body in packet for c in body),
            'ordinary_by_body': [sum(c in HEAD for c in body) for body in packet],
            'longest_ordinary_run': max(len(tuple(run)) for body in packet
                                        for included, run in groupby(body, key=HEAD.__contains__) if included)}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def manifest(path):
    data = path.read_bytes()
    return {'path': str(path.relative_to(ROOT)), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def display_packets(path, title, packets):
    lines = [title, '']
    seen = {}
    for replicate, index, packet in packets:
        identity = tuple(packet)
        aliases = seen.get(identity)
        label = f'Null {replicate}, setting {index}' if replicate else f'Eye setting {index}'
        lines.append(f'{label} {" / ".join(MENU[index - 1])}')
        if aliases is not None:
            lines.extend((f'Identical to {aliases}', ''))
            continue
        seen[identity] = label
        lines.extend(f'{name} [{len(text)}] {text}' for name, text in zip(SHORT_NAMES, packet))
        lines.append('')
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return len(seen)


def main():
    started = time.monotonic()
    OUT.mkdir(parents=True, exist_ok=True)
    plants = qualification()
    eyes = read_eyes()
    bodies = [details['body'] for details in eyes.values()]
    inventory = tuple(sorted({glyph for body in bodies for glyph in body}))
    assert len(inventory) == SIZE
    eye = apply_menu(bodies, eyes, inventory, [info['rows'] for info in eyes.values()])
    controls, best = [], {}
    rng = random.Random(SEED)
    for replicate in range(1, NULLS + 1):
        null, metadata = matched_null(bodies, rng)
        rows = [replay.scatter([info['frame']] + body, info['stencil']) for body, info in zip(null, eyes.values())]
        candidates = apply_menu(null, eyes, inventory, rows)
        summary = [metrics(packet) for packet in candidates]
        controls.append({'replicate': replicate, **metadata, 'metrics': summary})
        for index, (setting, packet, counts) in enumerate(zip(MENU, candidates, summary), 1):
            mask = setting[0]
            if mask not in best or counts['ordinary'] > best[mask][0]:
                best[mask] = (counts['ordinary'], replicate, index, packet)

    eye_path = OUT / 'eye_candidates.txt'
    eye_distinct = display_packets(eye_path, 'Complete W222 Eye outputs',
                                   [(0, i, packet) for i, packet in enumerate(eye, 1)])
    null_path = OUT / 'selected_nulls.txt'
    display_packets(null_path, 'W222 ordinary-alphabet maxima among 39 matched nulls',
                    [best[mask][1:] for mask in MASKS])
    plan_path = OUT / 'physical_pair_coordinates.json'
    write_json(plan_path, {name: {'pairs': [{'body_positions': [a, b], 'body_pair_index': i,
                                            'row_pair_index': j, 'physical_row_pair': info['stencil'][a + 1].row_pair,
                                            'coordinates': [info['stencil'][k + 1].coordinates for k in (a, b)]}
                                           for a, b, i, j in info['pairs']],
                                 'singletons': [{'body_position': k, 'coordinates': info['stencil'][k + 1].coordinates}
                                                for k in info['singletons']]}
                           for name, info in eyes.items()})
    write_json(RECEIPTS / 'literal.json', {
        'command': 'python3 -B scripts/work/W222/trial.py',
        'inputs': [manifest(MESSAGES), manifest(TRIGRAMS)],
        'outputs': [manifest(path) for path in (eye_path, null_path, plan_path)],
        'pins': ''.join(map(str, PINS)), 'alphabet': ALPHABET, 'inventory': inventory,
        'menu': [{'id': i, 'mask': m, 'keyword': k, 'reset': r} for i, (m, k, r) in enumerate(MENU, 1)],
        'geometry': {name: {'body_length': len(info['body']), 'frame': info['frame'],
                            'row_trigram_counts': list(Counter(t.row_pair for t in info['stencil'][1:]).values()),
                            'pairs': len(info['pairs']), 'singletons': info['singletons'],
                            'body_row_differing_pairs': sum(PINS[i % 30] != PINS[j % 30]
                                                           for _, _, i, j in info['pairs'])}
                     for name, info in eyes.items()},
        'plants': plants, 'eye_metrics': [metrics(packet) for packet in eye],
        'distinct_eye_packets': eye_distinct,
        'null_master_seed': SEED, 'null_prefix': PREFIX, 'nulls': controls,
        'selected_nulls': {mask: {'ordinary': best[mask][0], 'replicate': best[mask][1],
                                  'setting': best[mask][2]} for mask in MASKS},
        'eye_roundtrip_bodies': len(MENU) * len(eyes),
        'null_roundtrip_bodies': NULLS * len(MENU) * len(eyes),
        'wall_seconds': round(time.monotonic() - started, 6),
    })
    print(f'{len(plants)} plants, {len(MENU)} Eye declarations ({eye_distinct} distinct), {len(controls)} nulls')


if __name__ == '__main__':
    main()
