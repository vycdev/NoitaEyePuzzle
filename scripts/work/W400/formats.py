"""W400 follow-up D: printed spaces and one word per native row pair."""

from collections import Counter
from itertools import permutations, product
from pathlib import Path
from random import Random
from time import perf_counter

from phases import PROTECTED, disjoint_score, native_groups
from replay import kernel, physical_panels
from screen import (ANCHORS, DRAW_CAP, NAMES, NULL_COUNT, P, RAW_NAMES, TITLE_FIELDS, Panel,
                    csv_panels, digest, draw_null, fill_panel, no_double, teach, title_inputs,
                    utc, write_receipt)


SETTINGS = tuple((layout, inset, anchor, law)
                 for layout, insets in (('spaces', (0,)), ('words', (0, 1, 2)))
                 for inset, anchor, law in product(insets, ANCHORS, range(2)))


def layouts(panels, alphabet):
    groups = tuple(tuple(tuple(alphabet.index(letter) for letter in word) for word in title.split())
                   for _, title in TITLE_FIELDS)
    spaced = tuple(tuple(alphabet.index(letter) for letter in title) for _, title in TITLE_FIELDS)
    result = {}
    for style, inset, mode, law in SETTINGS:
        lines = []
        for title_id, tokens in enumerate(groups):
            options = {}
            for i, panel in enumerate(panels):
                row_ends = tuple(pos for pos in range(1, len(panel.rows)) if panel.rows[pos - 1] != panel.rows[pos])
                row_ends = (0, *row_ends, len(panel.rows))
                last = len(row_ends) - 1 - int(mode == 'before_last_pair')
                if style == 'spaces':
                    literal = spaced[title_id]
                    end = row_ends[last]
                    positions = tuple(range(end - len(literal), end))
                else:
                    literal = sum(tokens, ())
                    if len(tokens) > last:
                        continue
                    segments = []
                    for row, word in enumerate(tokens, last - len(tokens) + 1):
                        end = row_ends[row] - inset
                        if end - len(word) < row_ends[row - 1]:
                            break
                        segments.append(tuple(range(end - len(word), end)))
                    if len(segments) < len(tokens):
                        continue
                    positions = sum(segments, ())
                if positions[0] >= PROTECTED:
                    assert tuple(sorted(set(positions))) == positions
                    options[i] = literal, positions
            lines.append(options)
        result[(style, inset, mode, law)] = tuple(lines)
    return result


def screen(panels, menu):
    result = {}
    for setting, options in menu.items():
        law = setting[-1]
        eligible = []
        for fields in options:
            local = {}
            for panel_id, (literal, positions) in fields.items():
                panel = panels[panel_id]
                corrected = tuple((panel.values[p] - law * panel.rows[p]) % P for p in positions)
                if teach({}, {}, literal, corrected):
                    local[panel_id] = literal, corrected
            eligible.append(local)
        matches = set()
        for holdout, candidates in enumerate(eligible):
            a, b = [label for label in range(3) if label != holdout]
            for i, j in product(eligible[a], eligible[b]):
                if i == j:
                    continue
                chart, inverse = {}, {}
                assert teach(chart, inverse, *eligible[a][i])
                if not teach(chart, inverse, *eligible[b][j]):
                    continue
                for k, (title, raw) in candidates.items():
                    if k in (i, j):
                        continue
                    predicted = tuple(t for t, letter in enumerate(title) if letter in chart)
                    if len(predicted) < 6 or any(chart[title[t]] != raw[t] for t in predicted):
                        continue
                    if teach(chart.copy(), inverse.copy(), title, raw):
                        assigned = [None] * 3
                        assigned[a], assigned[b], assigned[holdout] = i, j, k
                        matches.add((tuple(assigned), holdout, predicted))
        result[setting] = {'locals': [tuple(row) for row in eligible],
                           'matches': matches, 'score': disjoint_score({m[0] for m in matches})}
    return result


def replay_menu(panels, alphabet, result):
    checked = 0
    for setting, seen in result.items():
        style, inset, mode, law = setting
        reference = []
        for _, name in TITLE_FIELDS:
            literal = tuple(alphabet.index(c) for c in (name if style == 'spaces' else name.replace(' ', '')))
            windows = {}
            for p, panel in enumerate(panels):
                last = max(panel.rows) - (mode == ANCHORS[1])
                if style == 'spaces':
                    end = sum(row <= last for row in panel.rows)
                    cells = tuple(range(end - len(literal), end))
                else:
                    lengths = list(map(len, name.split()))
                    parts = []
                    for row, width in enumerate(lengths, last - len(lengths) + 1):
                        cells_in_row = [pos for pos, k in enumerate(panel.rows) if k == row]
                        if len(cells_in_row) < width + inset:
                            break
                        stop = len(cells_in_row) - inset
                        parts.append(cells_in_row[stop - width:stop])
                    if len(parts) != len(lengths):
                        continue
                    cells = tuple(p for part in parts for p in part)
                if cells[0] < PROTECTED:
                    continue
                checked += 1
                adjusted = tuple((panel.values[pos] + ((83 - law) * panel.rows[pos])) % 83 for pos in cells)
                if kernel(adjusted) == kernel(literal):
                    windows[p] = literal, adjusted
            reference.append(windows)
        assert [tuple(row) for row in reference] == seen['locals']
        actual = set()
        for ids in product(*reference):
            if len(set(ids)) != 3:
                continue
            spans = tuple(reference[i][p] for i, p in enumerate(ids))
            if kernel(sum((span[0] for span in spans), ())) != kernel(sum((span[1] for span in spans), ())):
                continue
            for i, (literal, _) in enumerate(spans):
                taught = set().union(*(span[0] for j, span in enumerate(spans) if i != j))
                known = tuple(k for k, letter in enumerate(literal) if letter in taught)
                if len(known) >= 6:
                    actual.add((ids, i, known))
        assert actual == seen['matches']
    return checked


def plant(panels, layout, law, kind, seed_index, rng):
    triples = tuple(ids for ids in product(*layout) if len(set(ids)) == 3)
    first = rng.choice(triples)
    second = rng.choice(tuple(ids for ids in triples if set(first).isdisjoint(ids)))
    for draw in range(1, DRAW_CAP + 1):
        a, b = (rng.sample(range(P), P) for _ in range(2))
        all_values = [{} for _ in panels]
        checks = []
        for ids in (first, second):
            for title_id, p in enumerate(ids):
                chart = b if kind == 'crossed' and title_id == seed_index % 3 else a
                title, positions = layout[title_id][p]
                all_values[p] = {pos: (chart[letter] + law * panels[p].rows[pos]) % P
                                 for letter, pos in zip(title, positions)}
                checks.append((p, title, positions, chart))
        if any(any(writes.get(pos + 1) == glyph for pos, glyph in writes.items()) for writes in all_values):
            continue
        packet = tuple(fill_panel(panel, writes, rng) for panel, writes in zip(panels, all_values))
        for p, title, positions, chart in checks:
            inverse = {glyph: letter for letter, glyph in enumerate(chart)}
            recovered = tuple(inverse[(packet[p].values[pos] - law * packet[p].rows[pos]) % 83] for pos in positions)
            assert recovered == title and no_double(packet[p].values)
        return packet, (first, second), draw
    raise RuntimeError(f'Print formatting plant capped for {kind}, {seed_index}')


def controls(panels, alphabet, menu):
    rng = Random(4001241)
    outputs = []
    for setting in SETTINGS:
        style, _, _, law = setting
        for kind in ('same', 'crossed'):
            for replicate in range(3 if style == 'spaces' else 1):
                packet, cohort, draws = plant(panels, menu[setting], law, kind, len(outputs), rng)
                result = screen(packet, menu)
                replay_menu(packet, alphabet, result)
                designated = sum(row[0] in cohort for row in result[setting]['matches'])
                assert designated == (6 if kind == 'same' else 0)
                outputs.append({'setting': setting, 'kind': kind, 'designated_forecasts': designated,
                                'score': max(row['score'] for row in result.values()), 'draws': draws})
    return outputs


def nulls(panels, alphabet, menu, method, seed, score):
    rng = Random(seed)
    groups = tuple(native_groups(panel) for panel in panels)
    maxima, tries = Counter(), Counter()
    local = Counter()
    for _ in range(NULL_COUNT):
        shuffled = [draw_null(panel, by_row, rng, method) for panel, by_row in zip(panels, groups)]
        packet = tuple(item[0] for item in shuffled)
        tries.update(item[1] for item in shuffled)
        for panel, new, rows in zip(panels, packet, groups):
            assert panel.values[:PROTECTED] == new.values[:PROTECTED]
            for positions in rows:
                a = tuple(panel.values[pos] for pos in positions)
                b = tuple(new.values[pos] for pos in positions)
                assert Counter(a) == Counter(b)
                if method == 'rotate':
                    assert any(a[i:] + a[:i] == b for i in range(len(a)))
        output = screen(packet, menu)
        replay_menu(packet, alphabet, output)
        maxima[max(row['score'] for row in output.values())] += 1
        for setting, row in output.items():
            local[setting[0]] += sum(map(len, row['locals']))
    return {'menu_maxima': maxima, 'draws': tries, 'locals_by_format': local,
            'inclusive_numerator': 1 + sum(n for k, n in maxima.items() if k >= score),
            'inclusive_denominator': NULL_COUNT + 1}


def main():
    start, tick = utc(), perf_counter()
    _, alphabet, _ = title_inputs()
    panels = csv_panels()
    independent = physical_panels(Panel, RAW_NAMES)
    assert panels == independent
    menu = layouts(panels, alphabet)
    plants = controls(panels, alphabet, menu)
    eye = screen(panels, menu)
    checks = replay_menu(independent, alphabet, eye)
    maximum = max(row['score'] for row in eye.values())
    eye_results = []
    for setting, result in eye.items():
        options = menu[setting]
        witnesses = []
        for ids, hold, known in sorted(result['matches']):
            fields = []
            for title_id, panel_id in enumerate(ids):
                literal, indices = options[title_id][panel_id]
                fields.append({'panel': NAMES[panel_id], 'body_cells': indices,
                               'text': ''.join(alphabet[letter] for letter in literal)})
            witnesses.append({'fields': fields, 'holdout': hold, 'forecast_offsets': known})
        eye_results.append({'setting': setting, 'eligible_spans': list(map(len, options)),
                            'forecasts_nominal': 3 * sum(all(p in line for p, line in zip(ids, options))
                                                         for ids in permutations(range(len(panels)), 3)),
                            'local_panels': [[NAMES[p] for p in line] for line in result['locals']],
                            'score': result['score'], 'witnesses': witnesses})
    print('Eye formatting maximum', maximum, 'physical spans checked', checks, flush=True)
    references = {method: nulls(panels, alphabet, menu, method, seed, maximum)
                  for method, seed in (('shuffle', 4001242), ('rotate', 4001243))}
    write_receipt('printed_formatting.json', {'started': start, 'ended': utc(), 'seconds': round(perf_counter() - tick, 4),
                                             'physical_replay_count': checks, 'controls': plants,
                                             'eye': eye_results, 'eye_maximum': maximum, 'nulls': references,
                                             'code_sha256': digest(Path(__file__))})


if __name__ == '__main__':
    main()
