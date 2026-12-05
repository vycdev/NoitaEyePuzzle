"""Independent physical and pairwise replay for the W355 Qin formulas."""

import json
from itertools import combinations

NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
SHORT_NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')


def physical_cells(raw):
    messages = json.loads(raw)['messages']
    decoded = []
    for ordinal, name in enumerate(NAMES):
        panel = messages[name]
        lines = panel['rendered_stream'].split('5')
        assert lines.pop() == '' and len(lines) % 2 == 0
        assert panel['engine_id'] == ordinal
        assert [list(map(int, line)) for line in lines] == panel['rows']
        claimed = panel['trigrams']
        physical = {(r, c) for r, line in enumerate(lines) for c in range(len(line))}
        exact = set()
        cells = []
        body_pair_starts = []
        for r in range(0, len(lines), 2):
            if cells:
                body_pair_starts.append(len(cells) - 1)
            # Strip each complete base-5 triangle from its physical 3-column band.
            for k in range(0, max(len(lines[r]), len(lines[r + 1])), 3):
                for kind, coords in (
                    ('up', ((r, k), (r, k + 1), (r + 1, k))),
                    ('down', ((r + 1, k + 2), (r + 1, k + 1), (r, k + 2))),
                ):
                    copies = physical.intersection(coords)
                    if not copies:
                        continue
                    assert len(copies) == 3 and not exact.intersection(copies)
                    exact.update(copies)
                    digits = ''.join(lines[y][x] for y, x in coords)
                    value = int(digits, 5)
                    cell = claimed[len(cells)]
                    assert cell == {
                        'index': len(cells), 'row_pair': r // 2, 'type': kind,
                        'coordinates': [list(coord) for coord in coords],
                        'digits': list(map(int, digits)), 'value': value,
                    }
                    cells.append((r // 2, kind, digits, value))
        assert exact == physical and len(cells) == len(claimed)
        assert [cell[3] for cell in cells] == panel['values']
        decoded.append((tuple(cells), tuple(body_pair_starts)))
    return tuple(decoded)


def literals(unit, down):
    assert unit in ('syllable', 'letter') and down in ('GAO', 'WEI')
    if unit == 'syllable':
        return (('GAN', 'YAN', 'ZHI'), ('GAN', 'GAO'), (down,))
    return ('GANYANZHI', 'GANGAO', down)


def equations(bodies, starts, unit, down, order):
    texts = literals(unit, down)
    groups = []
    for group in range(3):
        positions = []
        for slot in range(3):
            panel = 3 * group + slot
            for offset, token in enumerate(texts[order[slot]]):
                cell = starts[panel] + offset
                positions.append((token, bodies[panel][cell], SHORT_NAMES[panel], cell))
        groups.append(positions)
    return groups


def first_conflict(group):
    """A witness is two positions that disagree about whether the symbols coincide."""
    for left, right in combinations(group, 2):
        if (left[0] == right[0]) != (left[1] == right[1]):
            return left, right
    return None


def check_scan(bodies, body_starts, rows):
    """Verify every score by equality relations and lookups to all training copies."""
    expected_orders = {
        (a, b, 3 - a - b) for a in range(3) for b in range(3) if a != b
    }
    configs = {(row['unit'], row['down'], row['anchor'], tuple(row['order'])) for row in rows}
    assert len(rows) == 48 and configs == {
        (unit, down, anchor, order)
        for unit in ('syllable', 'letter') for down in ('GAO', 'WEI')
        for anchor in ('body1', 'native24') for order in expected_orders
    }
    details = []
    for row in rows:
        anchor = row['anchor']
        starts = (1,) * 9 if anchor == 'body1' else tuple(
            min(index for index in pair_starts if index >= 24) for pair_starts in body_starts
        )
        assert tuple(row['starts']) == starts
        spans = equations(bodies, starts, row['unit'], row['down'], row['order'])
        first = spans[0]
        first_failure = first_conflict(first)
        details.append(first_failure)
        assert (row['chart'] is None) == (first_failure is not None)
        if first_failure is not None:
            assert row['hits'] is None and row['score'] == 0 and not row['call']
            continue
        assert {(token, glyph) for token, glyph, _, _ in first} == set(map(tuple, row['chart']))
        hits = []
        for heldout in spans[1:]:
            assert len({x[0] for x in heldout}) >= 4
            assert all(any(source[0] == ref[0] for source in first) for ref in heldout)
            hits.append(sum(all((source[0] == ref[0]) == (source[1] == ref[1]) for source in first)
                            for ref in heldout))
        exact = all(first_conflict(first + group) is None for group in spans[1:])
        assert row['hits'] == hits and row['call'] == exact
        assert row['score'] == 18 * min(hits) // len(first)
    return details
