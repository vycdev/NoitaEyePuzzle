"""W400 follow-up A: exact compatibility with private native-row translations."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import groupby, permutations, product
from random import Random
from time import perf_counter

from screen import (ANCHORS, DRAW_CAP, NAMES, NULL_COUNT, P, Panel, RAW_NAMES, SETTINGS,
                    csv_panels, digest, draw_null, fill_panel, no_double, placement,
                    title_inputs, utc, write_receipt)
from replay import physical_panels


PROTECTED = 24
SCOPES = ('anchors', 'terminal', 'suffix')


@dataclass(frozen=True)
class Window:
    panel: int
    title: int
    start: int
    stop: int
    groups: tuple
    repeated: tuple
    terminal: bool
    anchor: str

    def address(self):
        return [NAMES[self.panel], self.start, self.stop]


def windows_for(panels, titles):
    windows = [[] for _ in titles]
    for panel_index, panel in enumerate(panels):
        prev_row = panel.rows.index(panel.rows[-1] - 1)
        for title_index, title in enumerate(titles):
            anchors = {placement(panel, mode, len(title)).stop: mode for mode in ANCHORS}
            for start in range(PROTECTED, len(panel.values) - len(title) + 1):
                stop = start + len(title)
                groups = tuple(tuple(positions) for _, positions in groupby(range(start, stop), panel.rows.__getitem__))
                repeated = []
                for cells in groups:
                    first = {}
                    for pos in cells:
                        prior = first.setdefault(title[pos - start], pos)
                        if prior != pos:
                            repeated.append((prior, pos))
                windows[title_index].append(Window(panel_index, title_index, start, stop, groups,
                                                   tuple(repeated), stop > prev_row, anchors.get(stop, '')))
    return tuple(tuple(rows) for rows in windows)


def observations(window, panels, titles, slope=0):
    body = panels[window.panel].values
    title = titles[window.title]
    return tuple(tuple((title[pos - window.start], (body[pos] - slope * pos) % P) for pos in group)
                 for group in window.groups)


def pack_components(components, modulus):
    """Decide whether translated residue sets can be made pairwise disjoint."""
    if not components:
        return True
    ordered = sorted(components, key=len, reverse=True)
    options = [tuple({sum(1 << ((rank + shift) % modulus) for rank in group)
                      for shift in range(modulus)}) for group in ordered[1:]]
    anchor = sum(1 << rank for rank in ordered[0])

    def extend(remaining, used):
        if not remaining:
            return True
        available = [tuple(option for option in group if not option & used) for group in remaining]
        index = min(range(len(available)), key=lambda i: len(available[i]))
        return any(extend(available[:index] + available[index + 1:], used | option)
                   for option in available[index])

    return extend(options, anchor)


def compatibility(groups, modulus=P):
    """Eliminate letter coordinates with repeated-letter equations on row phases."""
    graph = [[] for _ in groups]
    first = {}
    for row, observations_in_row in enumerate(groups):
        for letter, glyph in observations_in_row:
            ref, other = first.setdefault(letter, (row, glyph))
            if row == ref:
                if glyph != other:
                    return 'difference_conflict'
            else:
                delta = (glyph - other) % modulus
                graph[ref].append((row, delta))
                graph[row].append((ref, -delta))

    phases = {}
    components = {}
    for root in range(len(groups)):
        if root in phases:
            continue
        phases[root], components[root] = 0, root
        pending = [root]
        while pending:
            src = pending.pop()
            for dst, delta in graph[src]:
                phase = (phases[src] + delta) % modulus
                if dst in phases:
                    if phases[dst] != phase:
                        return 'difference_conflict'
                else:
                    phases[dst], components[dst] = phase, root
                    pending.append(dst)

    used = defaultdict(set)
    for row, glyph in first.values():
        root = components[row]
        rank = (glyph - phases[row]) % modulus
        if rank in used[root]:
            return 'forced_inverse_collision'
        used[root].add(rank)
    return 'compatible' if pack_components(tuple(used.values()), modulus) else 'packing_conflict'


def local_candidates(panels, titles, windows):
    candidates = [[] for _ in titles]
    reasons = [Counter() for _ in titles]
    for title_id, placements in enumerate(windows):
        for window in placements:
            body = panels[window.panel].values
            if any(body[a] != body[b] for a, b in window.repeated):
                reasons[title_id]['difference_conflict'] += 1
                continue
            groups = observations(window, panels, titles)
            result = compatibility(groups)
            reasons[title_id][result] += 1
            if result == 'compatible':
                candidates[title_id].append((window, groups))
    return candidates, reasons


def trio_scope(windows):
    if windows[0].anchor and len({window.anchor for window in windows}) == 1:
        return SCOPES
    if all(window.terminal for window in windows):
        return SCOPES[1:]
    return SCOPES[2:]


def disjoint_score(triples):
    masks = {0}
    for triple in triples:
        mask = sum(1 << panel for panel in triple)
        masks.update({old | mask for old in masks if not old & mask})
    return max(bin(mask).count('1') // 3 for mask in masks)


def screen(panels, titles, windows):
    local, reasons = local_candidates(panels, titles, windows)
    compatible = {scope: [] for scope in SCOPES}
    join_failures = {scope: Counter() for scope in SCOPES}
    for trio in product(*local):
        spots = tuple(item[0] for item in trio)
        if len({window.panel for window in spots}) != len(titles):
            continue
        groups = tuple(group for _, rows in trio for group in rows)
        outcome = compatibility(groups)
        for scope in trio_scope(spots):
            join_failures[scope][outcome] += 1
            if outcome == 'compatible':
                compatible[scope].append(spots)
    return {'local': local, 'reasons': reasons, 'join_counts': join_failures, 'compatible': compatible,
            'scores': {scope: disjoint_score({tuple(w.panel for w in trio) for trio in packets})
                       for scope, packets in compatible.items()}}


def nominal_counts(windows):
    totals = Counter()
    by_title_panel = [defaultdict(list) for _ in windows]
    for index, entries in enumerate(windows):
        for window in entries:
            by_title_panel[index][window.panel].append(window)
    for ids in permutations(range(len(NAMES)), 3):
        eligible = tuple(by_title_panel[title][panel] for title, panel in enumerate(ids))
        for scope in SCOPES[1:]:
            n = 1
            for options in eligible:
                n *= sum(w.terminal for w in options) if scope == 'terminal' else len(options)
            totals[scope] += n
        for anchor in ANCHORS:
            if all(any(w.anchor == anchor for w in options) for options in eligible):
                totals['anchors'] += 1
    return dict(totals)


def native_groups(panel):
    return tuple(tuple(group) for _, group in groupby(range(PROTECTED, len(panel.values)), panel.rows.__getitem__))


def choose_window(options, style, rng):
    if style in ANCHORS:
        return next(w for w in options if w.anchor == style)
    if style == 'private_seam':
        return rng.choice([w for w in options if w.terminal and not w.anchor and len(w.groups) == 2])
    return rng.choice([w for w in options if not w.terminal])


def plant_windows(panels, titles, windows, style, kind, cat, rng, slope=0):
    cohort = rng.sample(range(len(panels)), 6)
    layouts = tuple(tuple(choose_window([w for w in windows[title_id] if w.panel == panel], style, rng)
                          for title_id, panel in enumerate(cohort[i:i + 3])) for i in (0, 3))
    keys = {'same': (0, 0, 0), 'split': (0, 1, 2),
            'crossed': tuple(int(i == cat % 3) for i in range(3))}[kind]
    for draw in range(1, DRAW_CAP + 1):
        charts = [rng.sample(range(P), P) for _ in range(max(keys) + 1)]
        offsets = [[rng.randrange(P) for _ in range(panel.rows[-1] + 1)] for panel in panels]
        writes = [{} for _ in panels]
        for triple in layouts:
            for window in triple:
                by_row = offsets[window.panel]
                native = panels[window.panel].rows
                literal = titles[window.title]
                a = slope[window.title] if isinstance(slope, tuple) else slope
                writes[window.panel] = {pos: (charts[keys[window.title]][letter] + a * pos + by_row[native[pos]]) % P
                                        for pos, letter in enumerate(literal, window.start)}
        if all(no_double(tuple(group.values())) for group in writes):
            packet = tuple(fill_panel(panel, values, rng) for panel, values in zip(panels, writes))
            return packet, layouts, charts, offsets, keys, draw
    raise RuntimeError(f'Plant chart draw capped for {kind}, {style}')


def run_plants(panels, titles, windows):
    from phases_replay import audit_screen, planted_cells

    rng = Random(4001211)
    outputs = []
    for style in (*ANCHORS, 'private_seam', 'early_suffix'):
        for kind in ('same', 'crossed', 'split'):
            for trial in range(6 if kind == 'same' else 3):
                packet, layouts, charts, offsets, keys, draws = plant_windows(
                    panels, titles, windows, style, kind, trial, rng)
                results = screen(packet, titles, windows)
                audit_screen(packet, titles, results)
                planted_cells(packet, titles, layouts, charts, offsets, keys, 0)
                intended = sum(triple in results['compatible']['suffix'] for triple in layouts)
                assert kind != 'same' or intended == 2
                outputs.append({'geometry': style, 'kind': kind, 'designated_compatible': intended,
                                'scores': results['scores'], 'draws': draws,
                                'layouts': [[w.address() for w in triple] for triple in layouts]})
    return outputs


def run_nulls(panels, titles, windows, method, seed, eye_scores):
    from phases_replay import audit_screen

    groups = tuple(native_groups(panel) for panel in panels)
    rng = Random(seed)
    results = {scope: Counter() for scope in SCOPES}
    local_counts = [Counter() for _ in titles]
    draw_hist = Counter()
    for replicate in range(NULL_COUNT):
        shuffles = [draw_null(panel, rows, rng, method) for panel, rows in zip(panels, groups)]
        packet = tuple(item[0] for item in shuffles)
        draw_hist.update(tries for _, tries, _ in shuffles)
        for panel, null, rows in zip(panels, packet, groups):
            assert null.values[:PROTECTED] == panel.values[:PROTECTED]
            for group in rows:
                original = tuple(panel.values[i] for i in group)
                changed = tuple(null.values[i] for i in group)
                assert Counter(original) == Counter(changed)
                if method == 'rotate':
                    assert any(changed == original[k:] + original[:k] for k in range(len(original)))
        result = screen(packet, titles, windows)
        if replicate % 20 == 0:
            audit_screen(packet, titles, result)
        for scope in SCOPES:
            results[scope][result['scores'][scope]] += 1
        for index, options in enumerate(result['local']):
            local_counts[index][len(options)] += 1
    return {'maximum_distributions': results, 'local_count_distributions': local_counts,
            'draw_counts': draw_hist, 'independent_complete_null_replays': 20,
            'inclusive_numerators': {scope: 1 + sum(n for k, n in values.items() if k >= eye_scores[scope])
                                     for scope, values in results.items()},
            'inclusive_denominator': NULL_COUNT + 1}


def main():
    from phases_replay import audit_screen, finite_oracle

    start, tick = utc(), perf_counter()
    titles, _, _ = title_inputs()
    panels = csv_panels()
    independent = physical_panels(Panel, RAW_NAMES)
    assert panels == independent
    windows = windows_for(panels, titles)
    finite = finite_oracle(compatibility, 4001214)
    controls = run_plants(panels, titles, windows)
    print(f'{len(controls)} phase controls and {finite} tiny exact comparisons checked', flush=True)
    eye = screen(panels, titles, windows)
    audit_screen(independent, titles, eye)
    print('Eye local', [len(candidates) for candidates in eye['local']], 'joint', eye['scores'], flush=True)
    nulls = {method: run_nulls(panels, titles, windows, method, seed, eye['scores'])
             for method, seed in (('shuffle', 4001212), ('rotate', 4001213))}
    data = {'started': start, 'ended': utc(), 'seconds': round(perf_counter() - tick, 4),
            'finite_cases': finite, 'local_total': [len(options) for options in windows],
            'nominal_distinct_panel_triples': nominal_counts(windows),
            'eye': {'placement_reasons': eye['reasons'], 'join_reasons': eye['join_counts'],
                    'scores': eye['scores'],
                    'local_addresses': [[w.address() for w, _ in options] for options in eye['local']],
                    'compatible_triples': {scope: [[w.address() for w in trio] for trio in matches[:64]]
                                           for scope, matches in eye['compatible'].items()}},
            'controls': controls, 'nulls': nulls,
            'code_sha256': {name: digest(__import__('pathlib').Path(__file__).with_name(name))
                            for name in ('phases.py', 'phases_replay.py')}}
    write_receipt('row_phases.json', data)


if __name__ == '__main__':
    main()
