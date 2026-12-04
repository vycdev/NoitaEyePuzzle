"""Standalone replay of W319 receipts, starting from individual physical eyes."""

import csv
import hashlib
import json
import random
import re
import time
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / 'results/work/W319'
NOTE = ROOT / 'notes/work/WORK_W319.md'
DATA = ROOT / 'data/derived'
ATLAS = ROOT / 'notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md'
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
FULL_NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
BASE = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ALPHABET = (BASE + ''.join(c for c in map(chr, range(32, 127)) if c not in BASE))[:83]
S = 83
PORTALS = ('TELEPORTATIUM', 'BURIEDEYE')


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def checked_file(pin):
    path = ROOT / pin['path']
    data = path.read_bytes()
    assert len(data) == pin['bytes'] and hashlib.sha256(data).hexdigest() == pin['sha256']
    return path


def gather_by_physical_eye(rows):
    glyphs = {}
    for r, line in enumerate(rows):
        for c, pupil in enumerate(line):
            column_group, slot = divmod(c, 3)
            down = slot == 2 or (r % 2 == 1 and slot == 1)
            if r % 2 == 0:
                digit_slot = (0, 1, 2)[slot]
            else:
                digit_slot = (2, 1, 0)[slot]
            key = r // 2, 2 * column_group + int(down)
            digits = glyphs.setdefault(key, [None] * 3)
            assert digits[digit_slot] is None
            digits[digit_slot] = str(pupil)
    results = []
    for (ordinal, slot), digits in sorted(glyphs.items()):
        assert None not in digits
        joined = ''.join(digits)
        results.append((ordinal, 'down' if slot % 2 == 1 else 'up', joined, int(joined, 5)))
    return results


def read_input():
    source = load_json(DATA / 'messages.json')['messages']
    assert tuple(source) == FULL_NAMES
    packet = [gather_by_physical_eye(source[name]['rows']) for name in FULL_NAMES]
    csv_reference = defaultdict(list)
    with (DATA / 'trigrams.csv').open(encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle):
            name = row['message']
            assert int(row['index']) == len(csv_reference[name])
            csv_reference[name].append((int(row['row_pair']), row['type'], row['digits_base5'], int(row['value'])))
    assert packet == [csv_reference[name] for name in FULL_NAMES]
    assert [[cell[3] for cell in row] for row in packet] == [source[name]['values'] for name in FULL_NAMES]
    return packet


def settings():
    for clock, routing, reverse in product(('ordinal', 'first'), ('side', 'parity'), (False, True)):
        label = f'{clock}/{routing}/{"reversed" if reverse else "normal"}'
        yield label, clock, routing, reverse, *PORTALS
    for chart, clock in product(PORTALS, ('ordinal', 'first')):
        yield f'{clock}/{chart}-{chart}', clock, 'side', False, chart, chart


def chart(word):
    return tuple(ALPHABET.index(c) for i, c in enumerate(word + ALPHABET) if c not in (word + ALPHABET)[:i])


def forward_tables(left, right):
    from_wire, to_wire = chart(left), chart(right)
    match = {wire: i for i, wire in enumerate(to_wire)}
    outbound = tuple(match[(S - wire) % S] for wire in from_wire)
    reverse = tuple(outbound.index(x) for x in range(S))
    assert all((to_wire[x] + from_wire[reverse[x]]) % S == 0 for x in range(S))
    return outbound, reverse


def origin(row):
    starts = {}
    return [starts.setdefault(t[0], i) for i, t in enumerate(row)]


def three_digits(value):
    return ''.join(str(value // (5 ** i) % 5) for i in (2, 1, 0))


def audit_body(plain, body_id, ciphertext, physical, setting, inventory, tables):
    _, clock, routing, reverse, _, _ = setting
    assert len(plain) == len(ciphertext) == len(physical) - 1
    body_rows = physical[1:]
    expected_digits = [three_digits(glyph) for glyph in ciphertext]
    actual_digits = []
    for char, row, first in zip(plain, body_rows, origin(body_rows)):
        ordinal = row[0]
        step = ordinal if clock == 'ordinal' else first
        switch = body_id % 2 == 1 if routing == 'side' else ordinal % 2 == 1
        image = tables[switch != reverse][(ALPHABET.index(char) - step) % S]
        actual_digits.append(three_digits(inventory[(image + step) % S]))
    assert actual_digits == expected_digits
    assert physical[0][2] == three_digits(physical[0][3])
    return (len(actual_digits) + 1) * 3


def accepted_tail(tail, rng):
    for i in range(1, 10001):
        row = list(tail)
        rng.shuffle(row)
        if all(a != b for a, b in zip(row, row[1:])):
            return row, i
    raise AssertionError('Recorded attempt cap is insufficient')


def replay_nulls(eyes, receipt):
    master = random.Random(receipt['null_seed'])
    prefix = receipt['null_prefix']
    for draw, recorded in enumerate(receipt['nulls'], 1):
        assert recorded['draw'] == draw
        for i, seed in enumerate(recorded['drawn_seeds']):
            assert seed == master.getrandbits(64)
            rng = random.Random(seed)
            rows, attempts = zip(*(accepted_tail(body[prefix:], rng) for body in eyes))
            legal = all(body[prefix - 1] != tail[0] for body, tail in zip(eyes, rows))
            last = i == len(recorded['drawn_seeds']) - 1
            assert legal == last
            if last:
                assert list(attempts) == recorded['accepted_tail_attempts']
                null = [body[:prefix] + tail for body, tail in zip(eyes, rows)]
                assert all(Counter(src) == Counter(dst) for src, dst in zip(eyes, null))
                assert sum(a != b for src, dst in zip(eyes, null) for a, b in zip(src, dst)) == recorded['changed_cells']
                yield null


def score(texts):
    return sum(c in BASE for plain in texts for c in plain)


def display(sets):
    lines = []
    for label, draw, texts in sets:
        title = 'Eyes' if draw is None else f'Null {draw}'
        lines.append(f'{title} | {label} | 30-palette {score(texts)}')
        lines.extend(f'{name} {text}' for name, text in zip(NAMES, texts))
        lines.append('')
    return '\n'.join(lines) + '\n'


def transcripts(receipt, raw):
    inventory = receipt['inventory']
    declared = list(settings())
    assert {key: list(chart(key)) for key in PORTALS} == receipt['charts']
    output_files = {Path(pin['path']).name: checked_file(pin) for pin in receipt['outputs']}
    texts = load_json(output_files['decoded.json'])
    assert texts['settings'] == [x[0] for x in declared]
    eye = [[t[3] for t in row[1:]] for row in raw]
    digits = bodies = 0
    eye_display, null_display = [], []
    records = [eye, *replay_nulls(eye, receipt)]
    assert len(records) == len(texts['nulls']) + 1 == 40
    for i, setting in enumerate(declared):
        label, _, _, _, left, right = setting
        tables = forward_tables(left, right)
        lead = texts['eyes'][i]
        selection = []
        for j, (record, packet) in enumerate(zip(records, [lead, *(block[i] for block in texts['nulls'])])):
            assert len(packet) == len(record) == len(raw)
            for k, (plain, glyphs, geometry) in enumerate(zip(packet, record, raw)):
                digits += audit_body(plain, k, glyphs, geometry, setting, inventory, tables)
                bodies += 1
            if j:
                assert receipt['nulls'][j - 1]['palette'][i] == score(packet)
                selection.append(score(packet))
        chosen = selection.index(max(selection))
        info = receipt['settings'][i]
        assert info['eye_palette'] == score(lead) and info['selected_draw'] == chosen + 1
        eye_display.append((label, None, lead))
        null_display.append((label, chosen + 1, texts['nulls'][chosen][i]))
    assert output_files['eyes.txt'].read_text(encoding='utf-8') == display(eye_display)
    assert output_files['selected_nulls.txt'].read_text(encoding='utf-8') == display(null_display)
    first = texts['eyes'][0][0]
    corrupt = ('B' if first[0] == 'A' else 'A') + first[1:]
    try:
        audit_body(corrupt, 0, eye[0], raw[0], declared[0], inventory, forward_tables(*PORTALS))
    except AssertionError:
        pass
    else:
        raise AssertionError('A changed transcript character passed replay')
    return {'replayed_bodies': bodies, 'replayed_physical_digits': digits,
            'transcript_fault_rejected': True, 'selected_nulls_verified': len(null_display)}


def atlas_scopes():
    window_pattern = re.compile(r'^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)')
    lines = ATLAS.read_text(encoding='utf-8').splitlines()
    scopes = {}
    for view, trim in (('full', 0), ('trim4', 4)):
        entries = {}
        for found in map(window_pattern.match, lines):
            if found is None:
                continue
            label, a, start, end, b, origin, stop = found.groups()
            left = [(NAMES.index(a), i) for i in range(int(start) + trim, int(end) - trim)]
            right = [(NAMES.index(b), i) for i in range(int(origin) + trim, int(stop) - trim)]
            entries[label] = set(zip(left, right))
        assert len(entries) == 18
        early = set().union(*list(entries.values())[:5])
        late = set().union(*list(entries.values())[5:])
        scopes[view] = {**entries, 'P01–P05': early, 'P06–P18': late, 'pooled': early | late}
    return scopes


def proof_cells(witness, mode, native, starts, ranking, allowed):
    clock, route, *_ = mode.split('/')
    independent = clock == 'independent_rows'

    def decode_coordinate(cell):
        body, position = cell
        ordinal, _, _, glyph = native[body][position + 1]
        phase = starts[body][position] if clock == 'first' else ordinal
        direction = body % 2 == 1 if route == 'side' else ordinal % 2 == 1
        return ordinal, phase, direction, ranking[glyph]

    cited = []
    if independent:
        arrow_pairs = []
        for a, b in witness['edges']:
            left, right = tuple(a), tuple(b)
            x, _, reverse_a, rank_a = decode_coordinate(left)
            y, _, reverse_b, rank_b = decode_coordinate(right)
            assert x == y == witness['ordinal']
            if witness['kind'] == 'same_direction':
                assert reverse_a == reverse_b and rank_a != rank_b
                arrow_pairs.append((rank_a, rank_b))
            else:
                assert reverse_a != reverse_b
                arrow_pairs.append((rank_b, rank_a) if reverse_a else (rank_a, rank_b))
            cited.append((left, right))
        assert list(map(list, arrow_pairs)) == witness['glyph_pairs_in_chart_ranks']
        if witness['kind'] != 'same_direction':
            first, second = arrow_pairs
            tied = 0 if witness['kind'] == 'conflicting_west' else 1
            assert first[tied] == second[tied] and first[1 - tied] != second[1 - tied]
    else:
        balance = Counter()
        constant = 0
        for _, factor, (a, b) in witness['terms']:
            left, right = tuple(a), tuple(b)
            _, s, left_reverse, left_rank = decode_coordinate(left)
            _, t, right_reverse, right_rank = decode_coordinate(right)
            balance[left_reverse, (left_rank - s) % S] -= factor
            balance[right_reverse, (right_rank - t) % S] += factor
            constant += factor * (s - t)
            cited.append((left, right))
        nonzero = {variable: value % S for variable, value in balance.items() if value % S}
        assert constant % S == witness['residual']
        if witness['kind'] == 'cycle':
            assert not nonzero and constant % S
        else:
            lhs, rhs = tuple(witness['left']), tuple(witness['right'])
            assert lhs != rhs and lhs[0] == rhs[0] and constant % S == 0
            assert nonzero == {lhs: S - 1, rhs: 1}
    assert cited and set(cited) <= allowed
    return {cell for edge in cited for cell in edge}


def copy_certificates(receipt, native):
    copies = load_json(RESULTS / 'copies.json')
    checked_file(copies['atlas'])
    ranking = {g: rank for rank, g in enumerate(receipt['inventory'])}
    starts = [origin(body[1:]) for body in native]
    scopes = atlas_scopes()
    direct = disjoint = 0
    injected = False
    for view, results in copies['eyes'].items():
        for mode, detail in results.items():
            for scope, proof in detail['witnesses'].items():
                if proof is not None:
                    proof_cells(proof, mode, native, starts, ranking, scopes[view][scope])
                    direct += 1
                    if proof['kind'] == 'tie' and len(proof['terms']) == 1 and not injected:
                        altered = json.loads(json.dumps(proof))
                        altered['terms'][0][1] += 1
                        try:
                            proof_cells(altered, mode, native, starts, ranking, scopes[view][scope])
                        except AssertionError:
                            injected = True
                        else:
                            raise AssertionError('A changed coefficient passed replay')
            for scope, proofs in detail['greedy_disjoint'].items():
                seen = set()
                for proof in proofs:
                    cells = proof_cells(proof, mode, native, starts, ranking, scopes[view][scope])
                    assert seen.isdisjoint(cells)
                    seen.update(cells)
                    disjoint += 1
    assert injected
    return {'standalone_copy_witnesses': direct, 'standalone_disjoint_witnesses': disjoint,
            'copy_coefficient_fault_rejected': injected}


def main():
    started = time.perf_counter()
    receipt = load_json(RESULTS / 'trial.json')
    protocol = NOTE.read_text(encoding='utf-8').split('## Test as fixed before running\n', 1)[1]
    protocol = protocol.split('\n## Follow-up', 1)[0].split('\n## What was run', 1)[0].strip()
    assert hashlib.sha256(protocol.encode()).hexdigest() == receipt['protocol_sha256']
    for pin in receipt['inputs']:
        checked_file(pin)
    raw = read_input()
    result = {'command': 'python3 -B scripts/work/W319/audit.py', 'raw_trigrams': sum(map(len, raw)),
              **transcripts(receipt, raw), **copy_certificates(receipt, raw),
              'elapsed_seconds': time.perf_counter() - started}
    (RESULTS / 'audit.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(result)


if __name__ == '__main__':
    main()
