"""W400 fixed three-title tail forecasts, plants and conditional nulls."""

from collections import Counter
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W400'
TITLE_FIELDS = (
    ('SOC028', 'TABULA SMARAGDINA'),
    ('SOC032', 'SECRETORUM HERMETIS'),
    ('SOC036', 'MAP OF GNOSIS'),
)
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
RAW_NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
P = 83
ANCHORS = ('end', 'before_last_pair')
SETTINGS = tuple(product((0, 1), ANCHORS))
NULL_COUNT = 399
DRAW_CAP = 10_000


@dataclass(frozen=True)
class Panel:
    values: tuple
    rows: tuple
    indicator: int

    def with_values(self, values):
        return Panel(tuple(values), self.rows, self.indicator)


@dataclass(frozen=True)
class Placement:
    start: int
    stop: int

    def cells(self):
        return range(self.start, self.stop)


def utc():
    return subprocess.check_output(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], text=True).strip()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_receipt(filename, data):
    (OUT / filename).write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')


def title_inputs():
    sys.path.insert(0, str(ROOT / 'scripts/work/W060'))
    from solver import ALPHABET

    packets = ROOT / 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
    records = {record['id']: record for record in json.loads(packets.read_text())['cribs']}
    for key, text in TITLE_FIELDS:
        record = records[key]
        assert record['text'] == text
        assert record['UTF8_sha256'] == sha256(text.encode()).hexdigest()
    assert records['SOC030']['text'] == 'IF ALL THE MOUNTAIN'
    assert len(set(ALPHABET)) == P
    titles = tuple(tuple(ALPHABET.index(letter) for letter in text.replace(' ', ''))
                   for _, text in TITLE_FIELDS)
    return titles, ALPHABET, digest(packets)


def csv_panels():
    glyphs = {name: [] for name in RAW_NAMES}
    pairs = {name: [] for name in RAW_NAMES}
    with (ROOT / 'data/derived/trigrams.csv').open(newline='', encoding='utf-8') as file:
        for record in csv.DictReader(file):
            name = record['message']
            assert int(record['index']) == len(glyphs[name])
            assert int(record['value']) == int(record['digits_base5'], 5)
            glyphs[name].append(int(record['value']))
            pairs[name].append(int(record['row_pair']))
    assert set().union(*glyphs.values()) == set(range(P))
    panels = tuple(Panel(tuple(glyphs[name][1:]), tuple(pairs[name][1:]), glyphs[name][0])
                   for name in RAW_NAMES)
    assert tuple(len(panel.values) for panel in panels) == LENGTHS
    assert all(panel.values[0] == 66 and no_double(panel.values) for panel in panels)
    return panels


def placement(panel, anchor, width):
    stop = len(panel.values)
    if anchor == 'before_last_pair':
        stop = panel.rows.index(panel.rows[-1])
    start = stop - width
    assert start >= 1
    return Placement(start, stop)


def no_double(values):
    return all(a != b for a, b in zip(values, values[1:]))


def teach(chart, inverse, title, labels):
    for letter, label in zip(title, labels):
        if chart.get(letter, label) != label or inverse.get(label, letter) != letter:
            return False
        chart[letter] = label
        inverse[label] = letter
    return True


def local_view(panel, title, step, anchor):
    span = placement(panel, anchor, len(title))
    labels = tuple((panel.values[cell] - step * panel.rows[cell]) % P for cell in span.cells())
    return labels if teach({}, {}, title, labels) else None


def max_disjoint(witnesses, require_one_chart=False):
    for count in range(min(3, len(witnesses)), 0, -1):
        for cohort in combinations(witnesses, count):
            if len({panel for witness in cohort for panel in witness['panels']}) != 3 * count:
                continue
            if require_one_chart:
                chart, inverse = {}, {}
                if not all(teach(chart, inverse, tuple(row['chart']), tuple(row['chart'].values()))
                           for row in cohort):
                    continue
            return count
    return 0


def screen(panels, titles):
    output = {}
    for step, anchor in SETTINGS:
        local = [{panel_id: labels for panel_id, panel in enumerate(panels)
                  if (labels := local_view(panel, title, step, anchor)) is not None}
                 for title in titles]
        witnesses = []
        trained = [0, 0, 0]
        for holdout, title in enumerate(titles):
            a, b = [label for label in range(3) if label != holdout]
            for i, j in product(local[a], local[b]):
                if i == j:
                    continue
                chart, inverse = {}, {}
                assert teach(chart, inverse, titles[a], local[a][i])
                if not teach(chart, inverse, titles[b], local[b][j]):
                    continue
                trained[holdout] += 1
                forecast = tuple(index for index, letter in enumerate(title) if letter in chart)
                if len(forecast) < 6:
                    continue
                for k, labels in local[holdout].items():
                    if k in (i, j) or any(chart[title[t]] != labels[t] for t in forecast):
                        continue
                    extended = chart.copy()
                    if not teach(extended, inverse.copy(), title, labels):
                        continue
                    assignment = [None] * 3
                    assignment[a], assignment[b], assignment[holdout] = i, j, k
                    witnesses.append({'panels': tuple(assignment), 'holdout': holdout,
                                      'positions': forecast, 'chart': extended})
        unique = {witness['panels']: witness for witness in witnesses}
        output[step, anchor] = {
            'local': tuple(tuple(rows) for rows in local),
            'trained': tuple(trained),
            'witnesses': witnesses,
            'disjoint': max_disjoint(tuple(unique.values())),
            'joint_chart_disjoint': max_disjoint(tuple(unique.values()), require_one_chart=True),
        }
    return output


def score(rows):
    return max(row['disjoint'] for row in rows.values())


def released_eye_rows(panels, rows, titles, alphabet):
    receipt = {}
    for (step, anchor), result in rows.items():
        witnesses = []
        for witness in result['witnesses']:
            fields = []
            for title_id, (panel_id, title) in enumerate(zip(witness['panels'], titles)):
                panel = panels[panel_id]
                span = placement(panel, anchor, len(title))
                chart = witness['chart']
                back = {label: letter for letter, label in chart.items()}
                labels = tuple(panel.values[cell] for cell in span.cells())
                encoded = tuple((chart[letter] + step * panel.rows[cell]) % P
                                for letter, cell in zip(title, span.cells()))
                assert encoded == labels
                readback = ''.join(alphabet[back[(label - step * panel.rows[cell]) % P]]
                                   for cell, label in zip(span.cells(), labels))
                assert readback == TITLE_FIELDS[title_id][1].replace(' ', '')
                fields.append({'panel': NAMES[panel_id], 'body_span': [span.start, span.stop],
                               'text': readback, 'glyphs': labels})
            witnesses.append({'holdout': TITLE_FIELDS[witness['holdout']][0], 'fields': fields,
                              'forecast_title_indices': witness['positions']})
        receipt[f'{step}:{anchor}'] = {
            'local_panels': [[NAMES[panel] for panel in local] for local in result['local']],
            'training_pairs_by_holdout': result['trained'],
            'disjoint': result['disjoint'],
            'joint_chart_disjoint': result['joint_chart_disjoint'],
            'witnesses': witnesses,
        }
    return receipt


def fill_panel(panel, writes, rng):
    body = [66]
    for cell in range(1, len(panel.values)):
        if cell in writes:
            glyph = writes[cell]
        else:
            forbidden = {body[-1], writes.get(cell + 1)}
            glyph = rng.choice([rank for rank in range(P) if rank not in forbidden])
        assert glyph != body[-1]
        body.append(glyph)
    return panel.with_values(body)


def build_plant(panels, titles, step, anchor, style, replicate, rng):
    assigned = rng.sample(range(9), 6)
    cohort = tuple(assigned[:3]), tuple(assigned[3:])
    chart_ids = {'same': (0, 0, 0), 'split': (0, 1, 2),
                 'crossed': tuple(int(i == replicate % 3) for i in range(3))}[style]
    for draw in range(1, DRAW_CAP + 1):
        charts = [rng.sample(range(P), P) for _ in range(max(chart_ids) + 1)]
        writings = [{} for _ in panels]
        for triple in cohort:
            for title_id, panel_id in enumerate(triple):
                panel = panels[panel_id]
                title = titles[title_id]
                span = placement(panel, anchor, len(title))
                chart = charts[chart_ids[title_id]]
                writings[panel_id] = {cell: (chart[letter] + step * panel.rows[cell]) % P
                                     for letter, cell in zip(title, span.cells())}
        if not all(no_double(tuple(writes.values())) for writes in writings):
            continue
        plant = tuple(fill_panel(panel, writes, rng) for panel, writes in zip(panels, writings))
        return plant, cohort, charts, chart_ids, draw
    raise RuntimeError(f'Plant chart draw cap reached for {step}, {anchor}, {style}, {replicate}')


def intersections(panel, max_width):
    lo = min(placement(panel, anchor, max_width).start for anchor in ANCHORS)
    return tuple(tuple(i for i in range(lo, len(panel.values)) if row == panel.rows[i])
                 for row in sorted(set(panel.rows[lo:])))


def draw_null(panel, groups, rng, method):
    for draw in range(1, DRAW_CAP + 1):
        values = list(panel.values)
        changed = False
        for group in groups:
            original = [panel.values[i] for i in group]
            if method == 'shuffle':
                reordered = original.copy()
                rng.shuffle(reordered)
            else:
                offset = rng.randrange(len(original))
                reordered = original[offset:] + original[:offset]
            for i, value in zip(group, reordered):
                values[i] = value
            changed |= original != reordered
        if no_double(values):
            return panel.with_values(values), draw, changed
    raise RuntimeError(f'{method} null draw capped')


def run_nulls(panels, titles, method, seed, reference_scan):
    rng = Random(seed)
    groups = tuple(intersections(panel, max(map(len, titles))) for panel in panels)
    statistics = Counter()
    draws = Counter()
    changed_count = Counter()
    local = Counter()
    trained = Counter()
    for _ in range(NULL_COUNT):
        packet = []
        changed_panels = 0
        for panel, rows in zip(panels, groups):
            shuffled, tries, changed = draw_null(panel, rows, rng, method)
            draws[tries] += 1
            changed_panels += changed
            assert shuffled.values[:rows[0][0]] == panel.values[:rows[0][0]]
            for group in rows:
                original = tuple(panel.values[i] for i in group)
                new = tuple(shuffled.values[i] for i in group)
                assert Counter(original) == Counter(new)
                if method == 'rotate':
                    assert any(new == original[k:] + original[:k] for k in range(len(original)))
            packet.append(shuffled)
        changed_count[changed_panels] += 1
        result = screen(tuple(packet), titles)
        reference_scan(tuple(packet), titles, result)
        statistics[score(result)] += 1
        for (step, anchor), row in result.items():
            local[f'{step}:{anchor}'] += sum(map(len, row['local']))
            trained[f'{step}:{anchor}'] += sum(row['trained'])
    return {'menu_maxima': dict(statistics), 'draw_counts': dict(draws),
            'changed_panels_per_packet': dict(changed_count), 'local_spans': dict(local),
            'training_pairs': dict(trained), 'group_lengths': [list(map(len, row)) for row in groups]}


def run_plants(panels, titles, reference_scan, replay_plant):
    rng = Random(4001201)
    receipts = []
    for step, anchor in SETTINGS:
        for style in ('same', 'crossed', 'split'):
            for replicate in range(6 if style == 'same' else 3):
                packet, cohort, charts, ids, draws = build_plant(
                    panels, titles, step, anchor, style, replicate, rng)
                result = screen(packet, titles)
                reference_scan(packet, titles, result)
                replay_plant(packet, titles, step, anchor, cohort, charts, ids)
                target = result[step, anchor]
                designated_count = sum(witness['panels'] in cohort for witness in target['witnesses'])
                assert designated_count == (6 if style == 'same' else 0)
                assert style != 'same' or target['joint_chart_disjoint'] >= 2
                receipts.append({'style': style, 'replicate': replicate, 'step': step, 'anchor': anchor,
                                 'panels': [[NAMES[p] for p in triple] for triple in cohort],
                                 'designated_forecasts': designated_count, 'menu_maximum': score(result),
                                 'chart_draws': draws})
    return receipts


def main():
    from replay import physical_panels, replay_plant, reference_scan

    started = utc()
    tick = perf_counter()
    titles, alphabet, source_hash = title_inputs()
    panels = csv_panels()
    independent = physical_panels(Panel, RAW_NAMES)
    assert panels == independent
    plants = run_plants(panels, titles, reference_scan, replay_plant)
    print(f'{len(plants)} full-size controls replayed', flush=True)
    eye = screen(panels, titles)
    reference_scan(independent, titles, eye)
    eye_maximum = score(eye)
    references = {}
    for method, seed in (('shuffle', 4001202), ('rotate', 4001203)):
        result = run_nulls(panels, titles, method, seed, reference_scan)
        result['inclusive_tail_numerator'] = 1 + sum(
            count for maximum, count in result['menu_maxima'].items() if maximum >= eye_maximum)
        result['inclusive_tail_denominator'] = NULL_COUNT + 1
        references[method] = result
        print(f'{method}: {result["menu_maxima"]}', flush=True)
    receipt = {
        'started': started, 'ended': utc(), 'seconds': round(perf_counter() - tick, 4),
        'inputs_sha256': {'titles': source_hash, 'csv': digest(ROOT / 'data/derived/trigrams.csv'),
                          'json': digest(ROOT / 'data/derived/messages.json')},
        'code_sha256': {name: digest(Path(__file__).with_name(name)) for name in ('screen.py', 'replay.py')},
        'raw_trigrams_replayed': sum(LENGTHS) + len(NAMES),
        'body_lengths': dict(zip(NAMES, LENGTHS)),
        'row_lengths': {name: dict(Counter(panel.rows)) for name, panel in zip(NAMES, panels)},
        'forecast_opportunities': [sum(letter in set().union(*(titles[j] for j in range(3) if j != i))
                                       for letter in title) for i, title in enumerate(titles)],
        'nominal_forecast_trials_per_packet': 6048,
        'eye_maximum': eye_maximum, 'eye': released_eye_rows(panels, eye, titles, alphabet),
        'plants_and_chart_controls': plants, 'nulls': references,
    }
    write_receipt('primary.json', receipt)
    print(json.dumps({'eye_maximum': eye_maximum, 'eye': receipt['eye'], 'seconds': receipt['seconds']}))


if __name__ == '__main__':
    main()
