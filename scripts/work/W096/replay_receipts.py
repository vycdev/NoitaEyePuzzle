"""Recheck the persisted tables and the 141-state contradiction from the CSV."""

from collections import Counter, defaultdict
import csv
import hashlib
import json

from joint import OUT, ROOT, save


def read(name):
    return json.loads((OUT / (name + '.json')).read_text())


def canonical_words():
    names = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4')
    panels = {name: [] for name in names}
    with (ROOT / 'data/derived/trigrams.csv').open(newline='') as handle:
        for row in csv.DictReader(handle):
            name = row['message']
            if name in panels:
                record = panels[name]
                assert len(record) == int(row['index'])
                digits = tuple(map(int, row['digits_base5']))
                glyph = sum(d * w for d, w in zip(digits, (25, 5, 1)))
                assert len(digits) == 3 and glyph == int(row['value'])
                record.append(glyph)
    return [panels[name][1:] for name in names]


def proof(words, receipt):
    following = defaultdict(set)
    arriving = defaultdict(set)
    outgoing = defaultdict(set)
    occupied = {0}
    prefixes = {()}
    for word in words:
        for i, c in enumerate(word):
            prefix = tuple(word[:i])
            target = (*prefix, c)
            prefixes.add(target)
            following[prefix].add(c)
            residue = (sum(prefix) - 83 * i) % 101
            new_residue = (sum(target) - 83 * (i + 1)) % 101
            outgoing[residue].add(c)
            arriving[new_residue].add(c)
            occupied.add(new_residue)
    split = {r for r in occupied if arriving[r] & outgoing[r]}
    assert len(occupied) == 101 and len(split) == 40
    glyphs = Counter()
    right = 0
    ties = []
    for line in receipt['xor_proof']:
        u, v = map(tuple, line['prefixes'])
        assert u in prefixes and v in prefixes and u != v
        r = (sum(u) - 83 * len(u)) % 101
        assert line['residue'] == r == (sum(v) - 83 * len(v)) % 101
        counts = Counter((*u, *v))
        assert sorted(c for c, count in counts.items() if count & 1) == line['support']
        glyphs.update(counts)
        if line['parity'] == 1:
            assert (u and u[-1] in following[v]) or (v and v[-1] in following[u])
            right += 1
        else:
            assert line['parity'] == 0 and r not in split
            positions = [[f'{name}/{len(prefix)}' for name, word in zip(
                ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4'), words)
                          if tuple(word[:len(prefix)]) == prefix] for prefix in (u, v)]
            ties.append({'residue': r, 'prefix_positions': positions})
    assert all(count % 2 == 0 for count in glyphs.values()) and right % 2 == 1
    return {'state_lower_bound': len(occupied) + len(split), 'conflict_rows': right, 'ties': ties}


def verify(rows, words, expected_states, degree, classes, bias=83, reset_bits=None):
    forward, reverse, declared = {}, {}, {}
    listed_states = set()
    for r, b, glyph, t, e in rows:
        assert 0 <= r < 101 and 0 <= t < 101 and 0 <= glyph < 83 and b in (0, 1) and e in (0, 1)
        assert t == (r + glyph - bias) % 101
        left, right = (r, b, glyph), (t, e, glyph)
        assert left not in forward and right not in reverse
        forward[left], reverse[right] = (t, e), (r, b)
        assert declared.setdefault((classes[r], glyph), (b + e) % 2) == (b + e) % 2
        listed_states.update(((r, b), (t, e)))
    assert not forward.keys() & reverse.keys() and len(listed_states) == expected_states
    if degree is not None:
        assert Counter((r, b) for r, b, _ in forward) == {state: degree for state in listed_states}
    initial = [0] * len(words) if reset_bits is None else reset_bits
    assert len(initial) == len(words)
    reached = {(0, b) for b in initial}
    for word, start in zip(words, initial):
        r, b = 0, start
        for glyph in word:
            r, b = forward[r, b, glyph]
            reached.add((r, b))
        for glyph in reversed(word):
            r, b = reverse[r, b, glyph]
        assert (r, b) == (0, start)
    assert reached == listed_states
    return {'bias': bias, 'state_count': len(listed_states), 'edge_count': len(rows),
            'steps_each_direction': sum(map(len, words)), 'classes': len(set(classes)),
            'table_sha256': hashlib.sha256(json.dumps(rows, separators=(',', ':')).encode()).hexdigest()}


def main():
    words = canonical_words()
    certificate = proof(words, read('screen')['outcomes'][0])
    by_label = [0] * 101
    by_residue = list(range(101))
    tables = {}
    for name, witness in read('frontier')['witnesses'].items():
        tables[f'frontier_{name}'] = verify(witness['rows'], words, 195, witness['degree'], by_label)
    local = read('local')['outcomes']['residue_glyph']['settings'][0]
    tables['local_30'] = verify(local['rows'], words, 141, 30, by_residue)
    for name, witness in read('grouped')['witnesses'].items():
        law, k = name.split('_')
        k = int(k)
        classes = [r % k if law == 'modulo' else r * k // 128 for r in range(101)]
        tables[name] = verify(witness['rows'], words, 141, 30, classes)
    value = read('classes')['arbitrary']['best_witness']
    tables['arbitrary_7'] = verify(value['rows'], words, 141, 30, value['classes'])
    boundary = read('boundary')
    high = boundary['saturation']['witness']
    tables['local_37'] = verify(high['rows'], words, 141, 37, by_residue)
    small = boundary['six_classes']['witness']
    tables['arbitrary_6'] = verify(small['rows'], words, 141, 30, small['classes'])
    compact = read('compact')['best']
    if compact is not None:
        tables['smaller_arbitrary'] = verify(compact['rows'], words, 141, 30, compact['classes'])
    global_witness = read('global_frontier')['witness']
    if global_witness is not None:
        tables['global_frontier'] = verify(global_witness['rows'], words, len(global_witness['states']),
                                           30, by_label, bias=global_witness['bias'])
    reset_witness = read('reset_bits').get('witness')
    if reset_witness is not None:
        tables['separate_bits'] = verify(reset_witness['rows'], words, len(reset_witness['states']),
                                         30, by_label, reset_bits=reset_witness['reset_bits'])
    matched = read('occupancy')['matched_controls']
    for name, degree in [('positive', 30), ('negative', None)]:
        plant = matched[name]
        tables[f'shape_{name}'] = verify(plant['rows'], plant['words'], 141, degree, by_label)
    save('audit', {'certificate': certificate, 'tables': tables})
    print(certificate)
    print({name: row['edge_count'] for name, row in tables.items()})


if __name__ == '__main__':
    main()
