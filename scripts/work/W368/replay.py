"""Independent physical and equality-partition replay of the W368 seal."""

from collections import Counter, defaultdict
import csv
from importlib.util import module_from_spec, spec_from_file_location
from itertools import chain, product
import json
from pathlib import Path
import random
import re
import time
import unicodedata

import screen

INDEPENDENT = spec_from_file_location('w328_replay', Path(__file__).resolve().parents[1] / 'W328/replay.py')
W328_REPLAY = module_from_spec(INDEPENDENT)
INDEPENDENT.loader.exec_module(W328_REPLAY)
independent_phonology = W328_REPLAY.phonology


def orthography(text):
    nfc = unicodedata.normalize('NFC', text.upper())
    return ''.join(c for c in nfc if unicodedata.category(c).startswith('L'))


def source_parts():
    book = screen.BOOK.read_bytes().decode('utf-8-sig').splitlines()
    anchors = ('SIELLONSAMPOSAATETTUNA', 'JOOLISIELTÄSAMPOSAATU')
    matching = [[i for i, line in enumerate(book) if orthography(line) == anchor] for anchor in anchors]
    assert all(len(m) == 1 for m in matching)
    indices = [first + delta for (first,) in matching for delta in range(4)]
    headings = [max(i for i, line in enumerate(book[:first]) if line.strip().endswith(' runo'))
                for (first,) in matching]
    assert [book[i].strip() for i in headings] == ['Yhdeksäsneljättä runo', 'Kahdesviidettä runo']
    printed = [book[i].strip() for i in indices]
    words = [tuple(re.sub(r"[^a-zåäö'-]", '', word.casefold().replace('’', "'"))
                   .strip("'-") for word in line.split()) for line in printed]
    letters = [[list(orthography(w)) for w in line] for line in words]
    assert [''.join(chain.from_iterable(line)) for line in letters] == list(map(orthography, printed))
    syllables = {policy: [[[s.upper() for s, _ in independent_phonology(word, policy)]
                            for word in line] for line in words] for policy in ('older', 'open')}
    assert syllables['older'] == syllables['open']
    return [i + 1 for i in indices], printed, words, {'letters': letters, 'syllables-older': syllables['older']}


def rebuild_eyes():
    payload = json.loads(screen.MESSAGES.read_bytes())['messages']
    values, triples = {}, {}
    for key, message in payload.items():
        panel = key[0].upper() + key[-1]
        # Bucket individual pupils by triangle. Directions are kept as slot offsets.
        axes = defaultdict(dict)
        rows = [list(map(int, row)) for row in message['rendered_stream'].rstrip('5').split('5')]
        assert rows == message['rows']
        for row_idx, row in enumerate(rows):
            for col, value in enumerate(row):
                block, residual = divmod(col, 3)
                if row_idx % 2 == 0:
                    down, slot = ((0, 0), (0, 1), (1, 2))[residual]
                else:
                    down, slot = ((0, 2), (1, 1), (1, 0))[residual]
                part = axes[(row_idx // 2, block, down)]
                assert slot not in part
                part[slot] = value
        cells = []
        for (pair, _, down), slots in sorted(axes.items()):
            assert set(slots) == {0, 1, 2}
            digits = ''.join(str(slots[k]) for k in range(3))
            cells.append((pair, 'down' if down else 'up', digits, int(digits, 5)))
        raw = tuple(cell[-1] for cell in cells)
        assert raw == tuple(message['values']) and raw[1] == 66
        triples[panel] = cells
        values[panel] = raw[1:]
    visited = set()
    with screen.CSV.open(newline='') as handle:
        for row in csv.DictReader(handle):
            panel = row['message'][0].upper() + row['message'][-1]
            index = int(row['index'])
            assert (panel, index) not in visited
            visited.add((panel, index))
            assert triples[panel][index] == (int(row['row_pair']), row['type'], row['digits_base5'], int(row['value']))
    assert len(visited) == sum(map(len, triples.values()))
    return values, len(visited)


def representatives(tape):
    return tuple(tape.index(token) for token in tape)


def atlas_rows(eyes):
    rows = json.loads(screen.ATLAS_JSON.read_bytes())['rows']
    result = []
    for row in rows:
        names = tuple(row['bodies'])
        coords = tuple(map(tuple, row['coordinates']))
        left, right = tuple(eyes[name][start:end] for name, (start, end) in zip(names, coords))
        assert len(left) == row['length'] == len(right)
        assert representatives(left) == representatives(right)
        result.append((row['id'], names, coords))
    return tuple(result)


def reorder(parts, order):
    out = {}
    for name, source in parts.items():
        lines = [tuple(chain.from_iterable(line[i] for i in perm)) for line, perm in zip(source, order)]
        widths = [len(line[perm[-1]]) for line, perm in zip(source, order)]
        out[name] = [(tuple(lines[i:i + 4]), tuple(widths[i:i + 4])) for i in (0, 4)]
    return out


def first_conflict(tokens, ranks, start):
    for pos, (token, rank) in enumerate(zip(tokens, ranks)):
        p, q = tokens.index(token), ranks.index(rank)
        if p != q:
            if p < pos and ranks[p] != rank:
                return ['forward', start + p, start + pos, token, ranks[p], rank]
            return ['inverse', start + q, start + pos, rank, tokens[q], token]
    return None


def oracle_leg(tokens, widths, observed, start, unit):
    merged = sum(tokens, ())
    cuts = [0]
    for line in tokens:
        cuts.append(cuts[-1] + len(line))
    train_count = cuts[2]
    plain = representatives(merged)
    cipher = representatives(observed)
    if plain[:train_count] != cipher[:train_count]:
        return {'status': 'train', 'training_conflict': first_conflict(merged[:train_count],
                                                                        observed[:train_count], start)}
    expected = {}
    ending_errors = []
    for i in (2, 3):
        for at in range(cuts[i], cuts[i + 1]):
            if plain[at] >= train_count:
                continue
            glyph = observed[plain[at]]
            ending = at >= cuts[i + 1] - widths[i]
            expected[start + at] = [i + 1, start + at, merged[at], glyph, ending]
            if ending and glyph != observed[at]:
                ending_errors.append([i + 1, start + at, merged[at], glyph, observed[at]])
    misses = sum(t[3] != observed[at - start] for at, t in expected.items())
    count = len({t[2] for t in expected.values()})
    if misses:
        status = 'forecast'
    elif plain != cipher:
        status = 'extension'
    elif count < (4 if unit == 'letters' else 2):
        status = 'support'
    else:
        status = 'pass'
        decoded = tuple(merged[rep] for rep in cipher)
        reencoded = tuple(observed[rep] for rep in plain)
        assert decoded == merged and reencoded == observed
    return {'status': status, 'expected': expected, 'count': count, 'ending_errors': ending_errors,
            'bad_forecasts': misses, 'complete_conflict': first_conflict(merged, observed, start),
            'train_view': {merged[i]: observed[i] for i in range(train_count) if plain[i] == i}}


def independent_score(edges):
    supports = {0}
    for a, b in set(edges):
        edge = (1 << screen.NAMES.index(a)) | (1 << screen.NAMES.index(b))
        supports |= {partial | edge for partial in supports if partial & edge == 0}
    return max(bin(support).count('1') // 2 for support in supports)


def oracle(bodies, geometry, source, check=None):
    states = []
    matches = []
    checks = Counter()
    for key, panels, anchor in geometry:
        _, unit, mode, assignment = key.split('/')
        assignment = int(assignment)
        trials = []
        for i in range(2):
            pi = i ^ assignment
            lines, widths = source[unit][pi]
            n = sum(map(len, lines))
            start = anchor[i][0] - (len(lines[0]) if mode == 'flank' else 0)
            if not 0 <= start <= len(bodies[panels[i]]) - n:
                break
            window = bodies[panels[i]][start:start + n]
            trials.append(oracle_leg(lines, widths, window, start, unit))
        if len(trials) != 2:
            status = 'B'
            if check is not None:
                assert check[key]['training'] is None
        else:
            leg_status = {trial['status'] for trial in trials}
            status = next((letter for name, letter in [('train', 'T'), ('forecast', 'F'),
                                                       ('extension', 'X'), ('support', 'S')]
                           if name in leg_status), 'P')
            if check is not None:
                for i, (trial, train, grade) in enumerate(zip(trials, check[key]['training'],
                                                            check[key]['grade']['legs'])):
                    assert trial['status'] == grade['status']
                    if trial['status'] == 'train':
                        assert trial['training_conflict'] == train['failure']
                        checks['training_conflicts'] += 1
                        continue
                    assert trial['train_view'] == train['chart']
                    assert trial['count'] == grade['named_types']
                    assert trial['complete_conflict'] == grade['first_failure']
                    assert trial['bad_forecasts'] == grade['bad_forecasts']
                    assert trial['ending_errors'] == grade['ending_errors']
                    for recorded in train['forecasts']:
                        line, at, source_name, glyph, other, ending = recorded
                        assert trial['expected'][at] == [line, at, source_name, glyph, ending]
                        assert other == trials[i ^ 1].get('train_view', {}).get(source_name)
                        checks['forecast_cells'] += 1
                        checks['ending_forecast_cells'] += int(ending)
                        checks['transport_cells'] += int(other is not None)
                    assert len(train['forecasts']) == len(trial['expected'])
            if status == 'P':
                matches.append((key, panels))
        states.append(status)
    return ''.join(states), matches, checks


def verify_plant(name, body, positive_body, site, parts, receipt):
    _, unit, mode, assignment = receipt['setting'].split('/')
    charts = receipt['truth']['charts']
    assignment = int(assignment)
    nominated_spans = {}
    fixed_counts = Counter()
    for leg, (panel, (anchor, _)) in enumerate(zip(site[1], site[2])):
        source_index = leg ^ assignment
        lines, _ = parts[unit][source_index]
        start = anchor - (len(lines[0]) if mode == 'flank' else 0)
        full = sum(lines, ())
        end = start + len(full)
        expected = tuple(charts[leg][t] for t in full)
        assert len(set(charts[leg].values())) == len(charts[leg])
        assert positive_body[panel][start:end] == expected
        assert all(0 <= g < 83 for g in expected)
        nominated_spans[panel] = range(start, end)
        if name.startswith('positive') or source_index == 0:
            assert body[panel][start:end] == expected
            continue
        tail_start = start + len(lines[0]) + len(lines[1])
        if receipt['truth']['adverse_kind'] == 'ending':
            assert body[panel][start:end - 1] == expected[:-1]
            assert body[panel][end - 1] not in charts[leg].values()
        else:
            assert body[panel][start:tail_start] == expected[:tail_start - start]
            assert all(body[panel][tail_start + i] == receipt['truth']['adverse_chart'][t]
                       for i, t in enumerate(sum(lines[2:], ())))
    for panel, glyphs in body.items():
        span = nominated_spans.get(panel, ())
        assert all(t == positive_body[panel][i] for i, t in enumerate(glyphs) if i not in span)
        assert glyphs[0] == 66
        assert all(0 <= t < 83 for t in glyphs)
        fixed_counts['doubles'] += sum(glyphs[i - 1] == glyphs[i] for i in range(1, len(glyphs)))
        if name.startswith('positive'):
            assert all(glyphs[i - 1] != glyphs[i] or (i in span and i - 1 in span)
                       for i in range(1, len(glyphs)))
    assert fixed_counts['doubles'] == receipt['raw_doubles']
    core = [body[panel][lo:hi] for panel, (lo, hi) in zip(site[1], site[2])]
    assert (representatives(core[0]) == representatives(core[1])) == receipt['nominated_core_isomorphic']


def run():
    begin = time.perf_counter()
    stamped = screen.utc()
    primary = json.loads((screen.RESULTS / 'primary.json').read_bytes())
    lines, printed, words, units = source_parts()
    assert lines == primary['line_numbers'] and printed == primary['source'] and units == primary['units']
    eyes, n_physical = rebuild_eyes()
    atlas = atlas_rows(eyes)
    assert atlas == screen.load_atlas()
    geometry = [(f'{row}/{unit}/{mode}/{assignment}', panels, core)
                for (row, panels, core), unit, mode, assignment in product(atlas, units, ('start', 'flank'), (0, 1))]
    by_key = {key: (key, panels, core) for key, panels, core in geometry}
    order = [list(range(len(line))) for line in words]
    parts = reorder(units, order)
    profile, matches, checked = oracle(eyes, geometry, parts, primary['eye_settings'])
    assert profile == primary['eye']['profile']
    assert independent_score([p for _, p in matches]) == primary['eye']['score']
    # Regenerate carriers with the production sampler, independently check each
    # nominated encoding, then grade every placement with the equality oracle.
    raw_printed, raw_words, raw_units, _ = screen.load_source()
    assert list(raw_printed) == printed
    synthetic = screen.cases(eyes, atlas, raw_words, raw_units)
    next(synthetic)
    for i in range(24):
        positive_body = None
        for label, body, _, key, _ in (next(synthetic), next(synthetic)):
            if label.startswith('positive'):
                positive_body = body
            assert positive_body is not None
            record = primary['plants'][label]
            assert record['setting'] == key and record['body_hash'] == screen.sha(screen.json_bytes(body))
            verify_plant(label, body, positive_body, by_key[key], parts, record)
            profile, matches, added = oracle(body, geometry, parts)
            assert profile == record['profile'] and [match for match, _ in matches] == record['passes']
            assert record['score'] == independent_score([p for _, p in matches])
            nominated = {key: {'training': record['training'], 'grade': record['grade']}}
            _, _, counts = oracle(body, [by_key[key]], parts, nominated)
            checked.update(counts)
    rng = random.Random(368225399)
    for label, record in sorted(primary['shuffles'].items()):
        order = [list(range(len(line))) for line in words]
        for entries in order:
            rng.shuffle(entries)
        assert order == record['order'], label
        profile, matches, _ = oracle(eyes, geometry, reorder(units, order))
        assert profile == record['profile'] and [match for match, _ in matches] == record['passes']
        assert record['score'] == independent_score([p for _, p in matches])
    replay = {'started_utc': stamped, 'end_utc': screen.utc(), 'seconds': round(time.perf_counter() - begin, 6),
              'eye_input_sha256': screen.sha(screen.MESSAGES.read_bytes()),
              'atlas_json_sha256': screen.sha(screen.ATLAS_JSON.read_bytes()),
              'physical_triangles': n_physical, 'atlas_rows': len(atlas), 'eyes': len(geometry),
              'plant_settings': len(primary['plants']) * len(geometry),
              'shuffle_settings': len(primary['shuffles']) * len(geometry), 'detailed_replay': dict(checked)}
    screen.write(screen.RESULTS / 'primary_replay.json', replay)
    print(json.dumps(replay))


if __name__ == '__main__':
    run()
