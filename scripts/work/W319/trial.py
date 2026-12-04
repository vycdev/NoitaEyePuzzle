"""Run the frozen W319 supplied-key menu and verify its physical replay."""

import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter
from dataclasses import dataclass
from itertools import groupby, product
from pathlib import Path

import endpoint_replay

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'scripts/work/W222')]
from corpus import NAMES, triangles
from latin_homophonic_search import constrained_shuffle
import replay as physical

OUT = ROOT / 'generated/work_W319/scratch'
RESULTS = ROOT / 'results/work/W319'
NOTE = ROOT / 'notes/work/WORK_W319.md'
MESSAGES = ROOT / 'data/derived/messages.json'
CSV = ROOT / 'data/derived/trigrams.csv'
NAME_SHORT = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
TELEPORT, EYE = 'TELEPORTATIUM', 'BURIEDEYE'
HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ALPHABET = (HEAD + ''.join(chr(value) for value in range(32, 127) if chr(value) not in HEAD))[:83]
SIZE = len(ALPHABET)
PREFIX = 24
SEED = 20261203319
N_NULLS = 39

EN = ('THE RIVER ROSE DURING THE NIGHT. BY DAWN THE OLD FOOTBRIDGE WAS UNDER WATER, '
      'SO WE CARRIED THE MAIL OVER THE HILL TO THE NEXT VILLAGE. THE ROAD WAS EMPTY.')
FI = ('JOKI NOUSI YÖN AIKANA. AAMULLA VANHA SILTA OLI VEDEN ALLA, JOTEN VEIMME '
      'POSTIN MÄEN YLI SEURAAVAAN KYLÄÄN. TIELLÄ EI NÄKYNYT KETÄÄN.')


@dataclass(frozen=True)
class Setting:
    left: str
    right: str
    clock: str
    routing: str
    reverse: bool

    @property
    def label(self):
        if self.left == self.right:
            return f'{self.clock}/{self.left}-{self.right}'
        return f'{self.clock}/{self.routing}/{"reversed" if self.reverse else "normal"}'


CLOCKS = ('ordinal', 'first')
FIXED = tuple(Setting(TELEPORT, EYE, clock, routing, reverse)
              for clock, routing, reverse in product(CLOCKS, ('side', 'parity'), (False, True)))
DECOYS = tuple(Setting(key, key, clock, 'side', False)
               for key, clock in product((TELEPORT, EYE), CLOCKS))
MENU = FIXED + DECOYS


@dataclass(frozen=True)
class Body:
    name: str
    frame: int
    glyphs: list
    row_ids: list
    stencil: list
    rows: list


def literal_chart(keyword):
    return tuple(dict.fromkeys([ALPHABET.index(char) for char in keyword] + list(range(SIZE))))


def inverse(table):
    ordered = sorted(range(len(table)), key=table.__getitem__)
    assert [table[i] for i in ordered] == list(range(len(table)))
    return tuple(ordered)


def endpoint_tables(left_keyword, right_keyword):
    left, right = literal_chart(left_keyword), literal_chart(right_keyword)
    left_inv, right_inv = inverse(left), inverse(right)
    return (tuple(right_inv[-wire % SIZE] for wire in left),
            tuple(left_inv[-wire % SIZE] for wire in right))


def qualification_tables():
    assert SIZE == 83 and ALPHABET == physical.ALPHABET
    for left, right in dict.fromkeys((setting.left, setting.right) for setting in MENU):
        there, back = endpoint_tables(left, right)
        assert (there, back) == endpoint_replay.wires(ALPHABET, left, right)
        expected = tuple(range(SIZE))
        for origin in range(SIZE):
            forward = [(there[(rank - origin) % SIZE] + origin) % SIZE for rank in expected]
            backward = [(back[(rank - origin) % SIZE] + origin) % SIZE for rank in expected]
            assert tuple(forward[i] for i in backward) == expected
            assert tuple(backward[i] for i in forward) == expected


def decode(glyphs, name, row_ids, setting, glyph_ranks):
    forward, backward = endpoint_tables(setting.left, setting.right)
    result = []
    for row_pair, row_indices in groupby(range(len(glyphs)), key=row_ids.__getitem__):
        first, *rest = row_indices
        shift = row_pair if setting.clock == 'ordinal' else first
        bit = name.startswith('W') if setting.routing == 'side' else row_pair % 2
        use_forward = bool(bit) ^ setting.reverse
        table = forward if use_forward else backward
        for index in (first, *rest):
            rank = glyph_ranks[glyphs[index]]
            result.append(ALPHABET[(table[(rank - shift) % SIZE] + shift) % SIZE])
    return ''.join(result)


def read_eyes():
    archived = json.loads(MESSAGES.read_text(encoding='utf-8'))['messages']
    assert list(archived) == NAMES
    csv_rows = {name: [] for name in NAMES}
    with CSV.open(encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle):
            entries = csv_rows[row['message']]
            assert int(row['index']) == len(entries)
            entries.append((int(row['row_pair']), row['type'], row['digits_base5'], int(row['value'])))
    eyes = []
    for name, short in zip(NAMES, NAME_SHORT):
        obj = archived[name]
        rows = obj['rows']
        stencil = physical.reconstruct(rows)
        canonical = triangles(rows)
        assert obj['trigrams'] == canonical and len(canonical) == len(stencil)
        assert obj['rendered_stream'] == ''.join(''.join(map(str, row)) + '5' for row in rows)
        for trigram, glyph in zip(canonical, stencil):
            assert trigram['coordinates'] == list(map(list, glyph.coordinates))
            assert trigram['digits'] == list(glyph.digits)
        reference = [(g.row_pair, g.direction, ''.join(map(str, g.digits)), g.value) for g in stencil]
        assert csv_rows[name] == reference
        frame, *glyphs = obj['values']
        assert obj['values'] == [g.value for g in stencil]
        assert stencil[1].row_pair == 0
        assert glyphs[0] == 66 and all(a != b for a, b in zip(glyphs, glyphs[1:]))
        eyes.append(Body(short, frame, glyphs, [t[0] for t in reference[1:]], stencil, rows))
    return eyes


def ranks(inventory):
    return {glyph: rank for rank, glyph in enumerate(inventory)}


def forward(plain, body, setting, inventory):
    tables = endpoint_replay.wires(ALPHABET, setting.left, setting.right)
    return endpoint_replay.forward(plain, body.name, body.stencil, body.frame, ALPHABET,
                                   inventory, setting.clock, setting.routing, setting.reverse, tables)


def shape(length, nrows, up_only):
    """Use a shorter, optionally up-only last row pair and ragged inner rows."""
    final = 7 if up_only else 8
    even_width, long_rows = divmod(length + 1 - final, nrows - 1)
    widths = [even_width + int(i < long_rows) for i in range(nrows - 1)] + [final]
    assert widths[-1] < min(widths[:-1]) and sum(widths) == length + 1
    return widths


def bilingual_plant(setting, packet_id, nrows, extra, inventory):
    candidates = []
    details = []
    for number, (name, base_plain) in enumerate(zip(('E1', 'W1'), (EN, FI))):
        plain = base_plain + (' ' + ALPHABET if extra else '')
        widths = shape(len(plain), nrows, up_only=number == 0)
        frame = 100 + 2 * (packet_id % 8) + number
        blank = physical.reconstruct(physical.layout(widths))
        expected = Body(name, frame, [], [], blank, [])
        encoded = forward(plain, expected, setting, inventory)
        rows = physical.scatter(encoded, blank)
        from_rows = triangles(rows)
        independent = physical.reconstruct(rows)
        assert [obj['value'] for obj in from_rows] == encoded == [g.value for g in independent]
        assert [obj['coordinates'] for obj in from_rows] == [list(map(list, g.coordinates)) for g in blank]
        body = Body(name, frame, encoded[1:], [obj['row_pair'] for obj in from_rows[1:]], independent, rows)
        matches = []
        for candidate in MENU:
            text = decode(body.glyphs, name, body.row_ids, candidate, ranks(inventory))
            if text == plain:
                matches.append(candidate.label)
                rebuilt = forward(text, body, candidate, inventory)
                assert rebuilt == encoded and physical.scatter(rebuilt, blank) == rows
        assert setting.label in matches
        candidates.append(set(matches))
        details.append({'name': name, 'body_length': len(plain), 'raw_widths': widths,
                        'frame': frame, 'exact_settings': matches})
    assert set.intersection(*candidates) == {setting.label}
    return {'packet': packet_id + 1, 'setting': setting.label, 'bodies': details}


def qualify():
    qualification_tables()
    inventory = tuple(g for g in range(124) if g % 3 != 1)
    assert len(inventory) == SIZE and 66 in inventory
    return [bilingual_plant(setting, i, 5 if i < 8 else i - 6, i >= 8, inventory)
            for i, setting in enumerate(FIXED * 2)]


def shuffle_packet(bodies, rng):
    originals = [body.glyphs for body in bodies]
    seeds = []
    for _ in range(100):
        seeds.append(rng.getrandbits(64))
        tails, attempts = constrained_shuffle([glyphs[PREFIX:] for glyphs in originals], seeds[-1])
        if any(glyphs[PREFIX - 1] == tail[0] for glyphs, tail in zip(originals, tails)):
            continue
        candidate = [glyphs[:PREFIX] + tail for glyphs, tail in zip(originals, tails)]
        for plain, cipher in zip(originals, candidate):
            assert plain[:PREFIX] == cipher[:PREFIX] and Counter(plain) == Counter(cipher)
            assert all(a != b for a, b in zip(cipher, cipher[1:]))
        changed = sum(a != b for original, row in zip(originals, candidate) for a, b in zip(original, row))
        assert changed > 0
        return candidate, {'drawn_seeds': seeds, 'accepted_tail_attempts': attempts, 'changed_cells': changed}
    raise RuntimeError('No valid prefix-24 packet within the declared attempt cap')


def apply_menu(bodies, observed, inventory):
    runs = []
    glyph_ranks = ranks(inventory)
    rendered = [physical.scatter([body.frame] + glyphs, body.stencil) for body, glyphs in zip(bodies, observed)]
    for setting in MENU:
        packet = []
        for body, glyphs, expected in zip(bodies, observed, rendered):
            plain = decode(glyphs, body.name, body.row_ids, setting, glyph_ranks)
            rebuilt = forward(plain, body, setting, inventory)
            assert rebuilt == [body.frame] + glyphs
            assert physical.scatter(rebuilt, body.stencil) == expected
            packet.append(plain)
        runs.append(packet)
    return runs


def palette(packet):
    return sum(c in HEAD for body in packet for c in body)


def longest_palette(packet):
    return max((sum(1 for _ in run) for body in packet for inside, run in groupby(body, HEAD.__contains__)
                if inside), default=0)


def manifest(path):
    data = path.read_bytes()
    return {'path': str(path.relative_to(ROOT)), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def display(path, packets):
    lines = []
    for setting, null_draw, packet in packets:
        label = f'Null {null_draw}' if null_draw else 'Eyes'
        lines.append(f'{label} | {setting.label} | 30-palette {palette(packet)}')
        lines.extend(f'{name} {text}' for name, text in zip(NAME_SHORT, packet))
        lines.append('')
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    began = time.perf_counter()
    protocol = NOTE.read_text(encoding='utf-8').split('## Test as fixed before running\n', 1)[1]
    protocol = protocol.split('\n## Follow-up', 1)[0].split('\n## What was run', 1)[0].strip()
    plants = qualify()
    eyes = read_eyes()
    observed = [body.glyphs for body in eyes]
    inventory = sorted({glyph for row in observed for glyph in row})
    assert len(inventory) == SIZE
    assert all(physical.scatter([body.frame] + body.glyphs, body.stencil) == body.rows for body in eyes)
    eye_outputs = apply_menu(eyes, observed, inventory)
    rng = random.Random(SEED)
    controls, null_outputs = [], []
    for draw in range(1, N_NULLS + 1):
        packet, metadata = shuffle_packet(eyes, rng)
        candidate = apply_menu(eyes, packet, inventory)
        scores = [palette(texts) for texts in candidate]
        controls.append({'draw': draw, **metadata, 'palette': scores})
        null_outputs.append(candidate)
    winners = [max(range(N_NULLS), key=lambda i: controls[i]['palette'][s]) for s in range(len(MENU))]
    OUT.mkdir(parents=True, exist_ok=True)
    eye_path = OUT / 'eyes.txt'
    null_path = OUT / 'selected_nulls.txt'
    all_path = OUT / 'decoded.json'
    display(eye_path, [(setting, 0, packet) for setting, packet in zip(MENU, eye_outputs)])
    display(null_path, [(setting, i + 1, null_outputs[i][s]) for s, (setting, i) in enumerate(zip(MENU, winners))])
    write_json(all_path, {'settings': [s.label for s in MENU], 'eyes': eye_outputs, 'nulls': null_outputs})
    counts = []
    for s, (setting, packet, winner) in enumerate(zip(MENU, eye_outputs, winners)):
        scores = [entry['palette'][s] for entry in controls]
        counts.append({'setting': setting.label, 'eye_palette': palette(packet),
                       'eye_longest_palette_run': longest_palette(packet),
                       'null_minimum': min(scores), 'null_maximum': max(scores),
                       'selected_draw': winner + 1,
                       'selected_longest_palette_run': longest_palette(null_outputs[winner][s])})
    receipt = {'command': 'python3 -B scripts/work/W319/trial.py', 'python': sys.version.split()[0],
               'protocol_sha256': hashlib.sha256(protocol.encode('utf-8')).hexdigest(),
               'inputs': [manifest(MESSAGES), manifest(CSV)],
               'charts': {key: literal_chart(key) for key in (TELEPORT, EYE)},
               'inventory': inventory, 'alphabet': ALPHABET,
               'geometry': [{'name': body.name, 'frame': body.frame, 'length': len(body.glyphs),
                             'raw_widths': list(Counter(slot.row_pair for slot in body.stencil).values())}
                            for body in eyes],
               'verified_raw_glyphs': sum(len(body.stencil) for body in eyes),
               'eye_replays': len(MENU) * len(eyes), 'null_replays': len(MENU) * len(eyes) * N_NULLS,
               'plant_replays': sum(len(p['bodies']) for p in plants), 'plant_packets': plants,
               'null_seed': SEED, 'null_prefix': PREFIX, 'nulls': controls, 'settings': counts,
               'outputs': [manifest(path) for path in (eye_path, null_path, all_path)],
               'elapsed_seconds': time.perf_counter() - began}
    write_json(RESULTS / 'trial.json', receipt)
    print(json.dumps({key: receipt[key] for key in ('elapsed_seconds', 'geometry', 'settings')}, indent=2))


if __name__ == '__main__':
    main()
