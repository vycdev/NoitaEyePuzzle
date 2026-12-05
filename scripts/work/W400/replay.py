"""Independent physical reader and equality-pattern oracle for the W400 menu."""

from itertools import permutations
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def physical_panels(panel_type, raw_names):
    data = json.loads((ROOT / 'data/derived/messages.json').read_text())['messages']
    panels = []
    for key in raw_names:
        record = data[key]
        paired = record['rendered_stream'].rstrip('5').split('5')
        assert len(paired) % 2 == 0
        assert [list(map(int, row)) for row in paired] == record['rows']
        flat = []
        pair_ids = []
        for row_id, (top, bottom) in enumerate(zip(paired[::2], paired[1::2])):
            up = tuple(zip(top[::3], top[1::3], bottom[::3]))
            down = tuple(zip(bottom[2::3], bottom[1::3], top[2::3]))
            assert len(up) in (len(down), len(down) + 1)
            assert 3 * (len(up) + len(down)) == len(top) + len(bottom)
            ordered = [trig for pair in zip(up, down) for trig in pair] + list(up[len(down):])
            flat += [int(''.join(trig), 5) for trig in ordered]
            pair_ids += [row_id] * len(ordered)
        assert flat == record['values']
        assert [(trig['value'], trig['row_pair']) for trig in record['trigrams']] == list(zip(flat, pair_ids))
        panels.append(panel_type(tuple(flat[1:]), tuple(pair_ids[1:]), flat[0]))
    return tuple(panels)


def span_for(panel, title, mode):
    end = len(panel.rows) if mode == 'end' else len(panel.rows) - panel.rows.count(panel.rows[-1])
    assert end - len(title) > 0
    return range(end - len(title), end)


def kernel(sequence):
    first = {}
    return tuple(first.setdefault(item, index) for index, item in enumerate(sequence))


def masks_maximum(assignments):
    packed = {0}
    for assignment in assignments:
        mask = sum(1 << panel for panel in assignment)
        packed.update({known | mask for known in packed if not known & mask})
    return max(bin(mask).count('1') // 3 for mask in packed)


def reference_scan(panels, titles, target):
    singles = [kernel(title) for title in titles]
    joint_letters = tuple(letter for title in titles for letter in title)
    joint_signature = kernel(joint_letters)
    for (advance, mode), result in target.items():
        values = [[tuple((panel.values[cell] + (83 - advance) * panel.rows[cell]) % 83
                         for cell in span_for(panel, title, mode))
                   for panel in panels] for title in titles]
        allowed = [tuple(i for i, block in enumerate(options) if kernel(block) == signature)
                   for options, signature in zip(values, singles)]
        assert tuple(allowed) == result['local']
        matches = set()
        trained = []
        for missing in range(len(titles)):
            a, b = [label for label in range(3) if label != missing]
            signature = kernel(titles[a] + titles[b])
            trained.append(sum(kernel(values[a][i] + values[b][j]) == signature
                               for i in allowed[a] for j in allowed[b] if i != j))
        assert tuple(trained) == result['trained']
        if all(allowed):
            for i, j, k in permutations(range(len(panels)), len(titles)):
                if i not in allowed[0] or j not in allowed[1] or k not in allowed[2]:
                    continue
                if kernel(values[0][i] + values[1][j] + values[2][k]) != joint_signature:
                    continue
                for missing, title in enumerate(titles):
                    taught = set().union(*(titles[label] for label in range(3) if label != missing))
                    forecast = tuple(index for index, letter in enumerate(title) if letter in taught)
                    if len(forecast) >= 6:
                        matches.add(((i, j, k), missing, forecast))
        observed = {(row['panels'], row['holdout'], row['positions']) for row in result['witnesses']}
        assert matches == observed
        assert masks_maximum({panels for panels, _, _ in matches}) == result['disjoint']
        for row in result['witnesses']:
            i, j, k = row['panels']
            expected = dict(zip(joint_letters, values[0][i] + values[1][j] + values[2][k]))
            assert expected == row['chart']


def replay_plant(panels, titles, advance, mode, cohort, charts, ids):
    for placement in cohort:
        for title_id, (panel_id, literal) in enumerate(zip(placement, titles)):
            panel = panels[panel_id]
            base = charts[ids[title_id]]
            inv = {rank: letter for letter, rank in enumerate(base)}
            positions = span_for(panel, literal, mode)
            assert tuple(inv[(panel.values[pos] - advance * panel.rows[pos]) % 83]
                         for pos in positions) == literal
