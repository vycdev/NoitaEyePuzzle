"""Check signed transports forced by repeating contiguous action words."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, groupby, permutations
import json
from random import Random
import resource
from time import monotonic, process_time

from run import GENERATED, RESULTS, SEED, paired_plant, rebuild_csv, stamp, write

NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')


def runs(words):
    occurrences = defaultdict(list)
    for p, word in enumerate(words):
        for t, action in enumerate(word):
            occurrences[action].append((p, t))
    found = []
    for cells in occurrences.values():
        for (p, t), (q, u) in combinations(cells, 2):
            if t and u and words[p][t - 1] == words[q][u - 1]:
                continue
            size = 0
            for a, b in zip(words[p][t:], words[q][u:]):
                if a != b:
                    break
                size += 1
            if size > 1:
                found.append((p, t, q, u, size))
    return sorted(found)


def diagonal_runs(words):
    """Independent census by comparing complete diagonals of every panel pair."""
    found = []
    for p, q in combinations_with_replacement(range(len(words)), 2):
        a, b = words[p], words[q]
        offsets = range(1, len(b)) if p == q else range(1 - len(a), len(b))
        for shift in offsets:
            first, end = max(0, -shift), min(len(a), len(b) - shift)
            agrees = lambda i: a[i] == b[i + shift]
            for match, positions in groupby(range(first, end), agrees):
                if match:
                    cells = list(positions)
                    if len(cells) > 1:
                        found.append((p, cells[0], q, cells[0] + shift, len(cells)))
    return sorted(found)


def complete_sites(locations, n):
    unused = iter(sorted(set(range(n)) - set(locations.values())))
    return {g: locations[g] if g in locations else next(unused) for g in range(n)}


def rotation(pairs, n):
    self_edges = [(a, b) for a, b in pairs if a == b]
    nonself = [(a, b) for a, b in pairs if a != b]
    if not nonself:
        return {'coordinates': {g: g for g in range(n)}, 'offset': 0}
    if self_edges:
        return {'kind': 'rot_fixed_and_moved', 'edges': [self_edges[0], nonself[0]]}
    forward = dict(pairs)
    passed = set()
    paths = []
    starts = set(forward) - {b for _, b in pairs}
    for first in sorted(starts):
        path = [first]
        while path[-1] in forward:
            path.append(forward[path[-1]])
        passed.update(path)
        paths.append(path)
    for first in sorted(set(forward) - passed):
        if first in passed:
            continue
        circle = [first]
        while forward[circle[-1]] != first:
            circle.append(forward[circle[-1]])
        if len(circle) != n:
            return {'kind': 'rot_short_cycle', 'edges': [(a, forward[a]) for a in circle]}
        passed.update(circle)
        paths.append(circle)
    ordered = [g for path in paths for g in path]
    return {'coordinates': complete_sites({g: i for i, g in enumerate(ordered)}, n), 'offset': 1}


def reflection(pairs, n):
    fixed = [(a, b) for a, b in pairs if a == b]
    if len(fixed) > 1:
        return {'kind': 'ref_two_fixed', 'edges': fixed[:2]}
    partner, origins = {}, {}
    for a, b in pairs:
        for x, y in ((a, b), (b, a)):
            if x in partner and partner[x] != y:
                return {'kind': 'ref_conflicting_partner', 'edges': [origins[x], (a, b)]}
            partner[x] = y
            origins[x] = (a, b)
    locations = {fixed[0][0]: 0} if fixed else {}
    pairs_with_two = [(a, b) for a, b in sorted(partner.items()) if a < b]
    for i, (a, b) in enumerate(pairs_with_two, 1):
        locations[a], locations[b] = i, -i % n
    return {'coordinates': complete_sites(locations, n), 'offset': 0}


def replay_pairs(pairs, result, sign, n):
    if 'coordinates' in result:
        locations = result['coordinates']
        assert set(locations) == set(locations.values()) == set(range(n))
        assert all((sign * locations[a] + result['offset']) % n == locations[b] for a, b in pairs)
        return True
    edges = [tuple(e) for e in result['edges']]
    assert all(e in pairs for e in edges) and len(edges) == len(set(edges))
    kind = result['kind']
    if sign == 1:
        if kind == 'rot_fixed_and_moved':
            assert len(edges) == 2 and sum(a == b for a, b in edges) == 1
        else:
            assert kind == 'rot_short_cycle' and 1 < len(edges) < n
            assert [b for _, b in edges] == [a for a, _ in edges[1:] + edges[:1]]
    elif kind == 'ref_two_fixed':
        assert len(edges) == 2 and all(a == b for a, b in edges)
    else:
        assert kind == 'ref_conflicting_partner'
        directions = set(edges) | {(b, a) for a, b in edges}
        assert len({a for a, _ in directions}) < len(directions)
    return False


def map_decision(pairs, n):
    assert len({a for a, _ in pairs}) == len({b for _, b in pairs}) == len(pairs)
    evidence = (rotation(pairs, n), reflection(pairs, n))
    possible = tuple(replay_pairs(pairs, item, sign, n) for item, sign in zip(evidence, (1, -1)))
    return possible, evidence


def analyze(words, rows, n):
    selected = runs(words)
    assert selected == diagonal_runs(words)
    records, pivots, conflict = [], {}, None
    action_numbers = {a: i for i, a in enumerate(dict.fromkeys(a for word in words for a in word))}
    for i, (p, t, q, u, length) in enumerate(selected):
        preceding = bool(t and u)
        offset = int(preceding)
        pairs = tuple(dict.fromkeys(zip(rows[p][t-offset:t+length], rows[q][u-offset:u+length])))
        options, evidence = map_decision(pairs, n)
        record = {'run': [NAMES[p], t + 1, NAMES[q], u + 1, length], 'previous_pair': preceding,
                  'options': options, 'named_pairs': len(pairs),
                  'obstructions': [entry for entry in evidence if 'kind' in entry]}
        records.append(record)
        if options[0] == options[1] or conflict is not None:
            continue
        mask = 0
        for a in (*words[p][:t], *words[q][:u]):
            mask ^= 1 << action_numbers[a]
        rhs = int(options[1])
        origins = {i}
        while mask:
            lead = mask.bit_length() - 1
            if lead not in pivots:
                pivots[lead] = mask, rhs, origins
                break
            row, value, used = pivots[lead]
            mask ^= row
            rhs ^= value
            origins ^= used
        if not mask and rhs:
            conflict = sorted(origins)
    if conflict is not None:
        action_counts, signs = Counter(), 0
        for i in conflict:
            p, t, q, u, _ = selected[i]
            action_counts.update(words[p][:t])
            action_counts.update(words[q][:u])
            assert sum(records[i]['options']) == 1
            signs += records[i]['options'][1]
        assert all(count % 2 == 0 for count in action_counts.values()) and signs % 2 == 1
    counts = Counter(tuple(row['options']) for row in records)
    return records, conflict, {key: counts[option] for key, option in (
        ('both', (True, True)), ('rotation_only', (True, False)), ('reflection_only', (False, True)),
        ('neither', (False, False)))}


def qualify_small(n):
    accepted = set()
    for coordinates in permutations(range(n)):
        for sign in (1, -1):
            for shift in range(n):
                deck = tuple(g for _, g in sorted(zip(coordinates, range(n))))
                image = [deck[(sign * coordinates[i] + shift) % n] for i in range(n)]
                for mask in range(1 << n):
                    accepted.add((sign, tuple((i, image[i]) for i in range(n) if mask >> i & 1)))
    checked = 0
    for size in range(n + 1):
        for source in combinations(range(n), size):
            for target in permutations(range(n), size):
                pairs = tuple(zip(source, target))
                options, _ = map_decision(pairs, n)
                assert options == tuple((sign, pairs) in accepted for sign in (1, -1))
                checked += 1
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'target'))
    stage = parser.parse_args().stage
    now = process_time(), monotonic()
    if stage == 'controls':
        small = {n: qualify_small(n) for n in (3, 5)}
        words = tuple(tuple(row) for row in json.loads((GENERATED / 'incidence.json').read_text()))
        actions = tuple(dict.fromkeys(a for word in words for a in word))
        rng = Random(SEED)
        records = []
        for _ in range(64):
            item = paired_plant(words, actions, rng)
            if item is None:
                continue
            pos, neg, _ = item
            pair = []
            for label, rows in (('dihedral', pos), ('arbitrary', neg)):
                decisions, conflict, counts = analyze(words, rows, 83)
                if label == 'dihedral':
                    assert not counts['neither'] and conflict is None
                pair.append({'moves': label, 'counts': counts, 'parity_conflict': conflict})
            records.append(pair)
            if len(records) == 8:
                break
        assert len(records) == 8
        receipt = {'tiny_partial_maps': small, 'controls': records, **stamp(now)}
    else:
        assert (RESULTS / 'transport_controls.json').exists()
        original = json.loads((RESULTS / 'target.json').read_text())
        assert original['stages'] and original['cpu_seconds'] < 2390
        resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
        model = rebuild_csv()
        results, conflict, counts = analyze(model.words, model.rows, 83)
        receipt = {'runs': results, 'counts': counts, 'parity_conflict': conflict, **stamp(now)}
    print(stage, {key: value for key, value in receipt.items() if key not in ('controls', 'runs')}, flush=True)
    write(RESULTS / f'transport_{stage}.json', receipt)


if __name__ == '__main__':
    main()
