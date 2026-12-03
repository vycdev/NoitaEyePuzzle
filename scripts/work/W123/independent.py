"""Read the physical eye rows and replay each candidate by raw cell address."""

import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MESSAGES = ROOT / 'data/derived/messages.json'


def physical_bodies():
    raw = json.loads(MESSAGES.read_text())['messages']
    full = {}
    coordinates = {}
    for name, message in raw.items():
        short = name[0].upper() + name[-1]
        vertices = defaultdict(dict)
        for row, line in enumerate(message['rows']):
            for col, digit in enumerate(line):
                # Classify each eye into a triangle and digit slot before ordering triangles.
                orientations = ((0, 0), (0, 1), (1, 2)) if row % 2 == 0 else ((0, 2), (1, 1), (1, 0))
                direction, digit_slot = orientations[col % 3]
                key = (row // 2, col // 3, direction)
                assert digit_slot not in vertices[key]
                vertices[key][digit_slot] = (row, col, digit)
        full[short] = []
        physical = []
        for index, key in enumerate(sorted(vertices)):
            assert sorted(vertices[key]) == [0, 1, 2]
            triangle = [vertices[key][j] for j in range(3)]
            coord = [[r, c] for r, c, _ in triangle]
            glyph = int(''.join(str(d) for _, _, d in triangle), 5)
            published = message['trigrams'][index]
            assert (coord, glyph) == (published['coordinates'], published['value'])
            assert glyph == message['values'][index]
            physical.append(coord)
            full[short].append(glyph)
        assert len(physical) == len(message['trigrams']) == len(message['values'])
        coordinates[short] = physical[1:]
    return full, {body: labels[1:] for body, labels in full.items()}, coordinates


def addresses(left_edge, right_edge, before, mark, mode):
    if before:
        addresses_near_core = range(right_edge - 1, left_edge - 1, -1)
    else:
        addresses_near_core = range(left_edge, right_edge)
    selected = []
    for addr in addresses_near_core:
        emitted = addr
        if mode in ('delete', 'both') and addr == mark:
            continue
        if mode in ('swap', 'both') and addr in (mark + 1, mark + 2):
            emitted = 2 * mark + 3 - addr
        selected.append(emitted)
        if len(selected) == 11:
            break
    assert len(selected) == 11
    return selected[::-1] if before else selected


def walking_rows(packet, entries, positions=range(8)):
    for id_, (source, a, b), (target, c, d) in entries:
        source_body, target_body = packet[source], packet[target]
        arrows = frozenset((source_body[x], target_body[y])
                           for x, y in zip(range(a, b), range(c, d)))
        assert len(arrows) == len({x for x, _ in arrows}) == len({y for _, y in arrows})
        for before in (True, False):
            spans = ((a - 12, a), (c - 12, c)) if before else ((b, b + 12), (d, d + 12))
            if not (0 <= spans[0][0] and 0 <= spans[1][0]
                    and spans[0][1] <= len(source_body) and spans[1][1] <= len(target_body)):
                continue
            names = (source, target)
            side = 'left' if before else 'right'
            footprint = frozenset((name, cell) for name, (start, end) in zip(names, spans)
                                  for cell in range(start, end))
            visit = positions(side) if callable(positions) else positions
            for edited, (start, _) in enumerate(spans):
                for position in visit:
                    mark = start + position
                    matches = []
                    for mode in ('identity', 'delete', 'both', 'swap'):
                        steps = [addresses(*bounds, before, mark, mode if k == edited else 'identity')
                                 for k, bounds in enumerate(spans)]
                        matches.append([(x, y, source_body[x], target_body[y])
                                        for x, y in zip(*steps)
                                        if (source_body[x], target_body[y]) in arrows])
                    yield ((id_, side, edited, position), packet[names[edited]][mark],
                           tuple(map(len, matches)), footprint, names, matches)


def overlap_components(rows):
    pending = set(range(len(rows)))
    components = []
    while pending:
        index = min(pending)
        pending.remove(index)
        in_component = [index]
        for other in in_component:
            joined = {i for i in pending if len(rows[i][3] & rows[other][3]) > 0}
            pending.difference_update(joined)
            in_component.extend(sorted(joined))
        components.append([rows[i] for i in in_component])
    return components


def verify(packet, entries, trials, result, positions=range(8), witnesses=False, extra_hit=None):
    expected = {(t.edge.id, t.edge.side, t.edited, t.position): (t.marker, t.scores) for t in trials}
    assert len(expected) == len(trials)
    verified = {'train': defaultdict(list), 'test': defaultdict(list)}
    matches = {}
    count = 0
    for row in walking_rows(packet, entries, positions):
        key, marker, (unmodified, deletion, combined, in_place), _, _, alignments = row
        assert expected.pop(key) == (marker, (unmodified, deletion, combined, in_place))
        count += 1
        if combined - unmodified >= 2 and combined - deletion >= 1 and (extra_hit is None or extra_hit(key)):
            verified['train' if int(key[0][1:]) <= 5 else 'test'][marker].append(row)
            if witnesses:
                matches[key] = alignments
    assert not expected

    trained = [0] * 83
    for marker, rows in verified['train'].items():
        trained[marker] = sum(max(row[2][2] - row[2][1] for row in group)
                              for group in overlap_components(rows))
    nominee = max(range(82, -1, -1), key=lambda rank: (trained[rank], -rank))
    groups = overlap_components(verified['test'][nominee])
    hit_count = min(len(groups), 1)
    for lgroup, rgroup in combinations(groups, 2):
        if any(len(set(lrow[4] + rrow[4])) == 4 for lrow in lgroup for rrow in rgroup):
            hit_count = 2
            break
    assert result['nominee'] == nominee
    assert result['statistic'] == hit_count
    assert result['training_scores'] == trained
    for phase, observed in (('train', 'training'), ('test', 'heldout')):
        assert sum(map(len, verified[phase].values())) == sum(map(len, result[observed].values()))
    return count, matches
