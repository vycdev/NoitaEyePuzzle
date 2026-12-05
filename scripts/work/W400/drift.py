"""W400 follow-up B: exact shared and private within-row slopes."""

from collections import Counter, defaultdict
from contextlib import contextmanager
from dataclasses import dataclass
from itertools import combinations, permutations, product
from pathlib import Path
from random import Random
import signal
from time import perf_counter

from drift_join import joined
from phases import (PROTECTED, SCOPES, choose_window, compatibility, disjoint_score,
                    native_groups, trio_scope, windows_for)
from replay import physical_panels
from screen import (ANCHORS, DRAW_CAP, NAMES, NULL_COUNT, P, RAW_NAMES, Panel, csv_panels,
                    digest, draw_null, fill_panel, no_double, title_inputs, utc, write_receipt)


LAWS = ('common', 'private')
CPU_CAP = 120


@dataclass(frozen=True)
class Block:
    positions: tuple
    letters: tuple
    equal: tuple
    unequal: tuple


def make_block(title, positions, modulus=P):
    pairs = tuple((i, j, pow(positions[j] - positions[i], -1, modulus))
                  for i, j in combinations(range(len(positions)), 2))
    equal = tuple(pair for pair in pairs if title[pair[0]] == title[pair[1]])
    unequal = tuple(pair for pair in pairs if title[pair[0]] != title[pair[1]])
    return Block(positions, title, equal, unequal)


def allowed_slopes(block, raw, modulus=P):
    def slope(pair):
        i, j, inv = pair
        return (raw[j] - raw[i]) * inv % modulus

    if not block.equal:
        return set(range(modulus)) - {slope(pair) for pair in block.unequal}
    forced = slope(block.equal[0])
    if any(slope(pair) != forced for pair in block.equal[1:]):
        return set()
    return set() if any(slope(pair) == forced for pair in block.unequal) else {forced}


def preparation(windows, titles):
    return {window: tuple(make_block(tuple(titles[window.title][pos - window.start] for pos in cells), cells)
                          for cells in window.groups) for options in windows for window in options}


def row_profiles(block, raw, slopes):
    choices = defaultdict(set)
    t0, c0 = block.positions[0], raw[0]
    for slope in slopes:
        residues = ((rank - c0 - slope * (pos - t0)) % P for pos, rank in zip(block.positions, raw))
        choices[tuple(zip(block.letters, residues))].add(slope)
    return tuple(choices.items())


def proposals(window, panel, blocks):
    rows = [None] * len(blocks)
    for idx in sorted(range(len(blocks)), key=lambda index: not bool(blocks[index].equal)):
        block = blocks[idx]
        raw = tuple(panel.values[pos] for pos in block.positions)
        legal = allowed_slopes(block, raw)
        if not legal:
            return ()
        rows[idx] = row_profiles(block, raw, legal)
    accepted = []
    for combo in product(*rows):
        groups = tuple(record[0] for record in combo)
        if compatibility(groups) == 'compatible':
            same = frozenset.intersection(*(frozenset(record[1]) for record in combo))
            accepted.append((groups, same))
    return tuple(accepted)


def screen(panels, windows, prepared):
    local = [dict() for _ in windows]
    for title_id, placements in enumerate(windows):
        for window in placements:
            found = proposals(window, panels[window.panel], prepared[window])
            if found:
                local[title_id][window] = found
    matches = {law: {scope: set() for scope in SCOPES} for law in LAWS}
    private, common = joined(local, compatibility)
    for law, feasible in (('private', private), ('common', common)):
        for triple in feasible:
            for scope in trio_scope(triple):
                matches[law][scope].add(triple)
    scores = {law: {scope: disjoint_score({tuple(w.panel for w in trio) for trio in matches[law][scope]})
                    for scope in SCOPES} for law in LAWS}
    return {'local': local, 'matches': matches, 'scores': scores}


@contextmanager
def packet_budget():
    def timeout(_, _frame):
        raise TimeoutError('W400 drift packet reached the process-second cap')

    original = signal.signal(signal.SIGPROF, timeout)
    signal.setitimer(signal.ITIMER_PROF, CPU_CAP)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, original)


def build_packet(panels, windows, titles, geometry, kind, rng):
    chosen = rng.sample(range(len(panels)), 6)
    layouts = tuple(tuple(choose_window([w for w in windows[i] if w.panel == panel], geometry, rng)
                          for i, panel in enumerate(chosen[first:first + 3])) for first in (0, 3))
    for draw in range(1, DRAW_CAP + 1):
        chart = [rng.sample(range(P), P) for _ in range(3 if kind == 'split' else 1)]
        common = rng.randrange(2, P)
        slopes = [tuple(common if kind == 'common' else rng.randrange(P) for _ in range(panel.rows[-1] + 1))
                  for panel in panels]
        phases = [tuple(rng.randrange(P) for _ in range(panel.rows[-1] + 1)) for panel in panels]
        all_values = [{} for _ in panels]
        for triple in layouts:
            for window in triple:
                p = window.panel
                mapping = chart[window.title if kind == 'split' else 0]
                for pos, letter in enumerate(titles[window.title], window.start):
                    row = panels[p].rows[pos]
                    all_values[p][pos] = (mapping[letter] + phases[p][row] + slopes[p][row] * pos) % P
        if all(no_double(tuple(writes.values())) for writes in all_values):
            packet = tuple(fill_panel(panel, writes, rng) for panel, writes in zip(panels, all_values))
            return packet, layouts, chart, slopes, phases, draw
    raise RuntimeError(f'Drift plant draw capped for {kind}, {geometry}')


def run_plants(panels, titles, windows, prepared):
    from drift_replay import audit_screen, verify_plant

    rng = Random(4001221)
    outputs = []
    for geometry in (*ANCHORS, 'private_seam', 'early_suffix'):
        for kind in ('common', 'private', 'split'):
            for trial in range(6):
                packet, layouts, chart, slopes, phases, draw = build_packet(panels, windows, titles, geometry, kind, rng)
                verify_plant(packet, titles, layouts, chart, slopes, phases, kind)
                with packet_budget():
                    result = screen(packet, windows, prepared)
                    audit_screen(packet, titles, result)
                designated = {law: sum(trio in result['matches'][law]['suffix'] for trio in layouts)
                              for law in LAWS}
                if kind in LAWS:
                    assert designated[kind] == 2
                    if geometry in ANCHORS:
                        assert all(trio in result['matches'][kind]['anchors'] for trio in layouts)
                    if geometry == 'private_seam':
                        assert all(trio in result['matches'][kind]['terminal'] for trio in layouts)
                outputs.append({'geometry': geometry, 'kind': kind, 'trial': trial,
                                'designated': designated, 'scores': result['scores'], 'draws': draw})
        print(f'Drift control geometry complete: {geometry}', flush=True)
    return outputs


def run_nulls(panels, titles, windows, prepared, seed, method, eye):
    from drift_replay import audit_screen

    rng = Random(seed)
    groups = tuple(native_groups(panel) for panel in panels)
    scores = {law: {scope: Counter() for scope in SCOPES} for law in LAWS}
    local_counts = {law: [Counter() for _ in titles] for law in LAWS}
    draws = Counter()
    for replica in range(NULL_COUNT):
        shuffles = tuple(draw_null(panel, rows, rng, method) for panel, rows in zip(panels, groups))
        draws.update(tries for _, tries, _ in shuffles)
        packet = tuple(item[0] for item in shuffles)
        for source, permuted, by_row in zip(panels, packet, groups):
            assert source.values[:PROTECTED] == permuted.values[:PROTECTED]
            for indices in by_row:
                before = tuple(source.values[i] for i in indices)
                after = tuple(permuted.values[i] for i in indices)
                assert Counter(before) == Counter(after)
                if method == 'rotate':
                    assert any(before[j:] + before[:j] == after for j in range(len(before)))
        with packet_budget():
            result = screen(packet, windows, prepared)
            if replica % 40 == 0:
                audit_screen(packet, titles, result)
        for law in LAWS:
            for scope in SCOPES:
                scores[law][scope][result['scores'][law][scope]] += 1
            for i, options in enumerate(result['local']):
                eligible = len(options) if law == 'private' else sum(any(slopes for _, slopes in rows) for rows in options.values())
                local_counts[law][i][eligible] += 1
    p = {law: {scope: (1 + sum(n for k, n in values.items() if k >= eye[law][scope])) / (NULL_COUNT + 1)
               for scope, values in by_scope.items()} for law, by_scope in scores.items()}
    return {'score_histograms': scores, 'local_count_histograms': local_counts, 'draw_counts': draws,
            'inclusive_tails': p, 'independent_complete_null_replays': 10}


def settings_totals(windows):
    by_panel = [defaultdict(list) for _ in windows]
    for i, entries in enumerate(windows):
        for window in entries:
            by_panel[i][window.panel].append(window)
    totals = {law: Counter() for law in LAWS}
    for assigned in permutations(range(len(NAMES)), 3):
        options = [by_panel[i][panel] for i, panel in enumerate(assigned)]
        for label in ('suffix', 'terminal', *ANCHORS):
            common, private = 1, 1
            for listing in options:
                picked = [w for w in listing if label == 'suffix' or
                          (label == 'terminal' and w.terminal) or w.anchor == label]
                common *= len(picked)
                private *= sum(P ** len(w.groups) for w in picked)
            scope = 'anchors' if label in ANCHORS else label
            totals['common'][scope] += P * common
            totals['private'][scope] += private
    return totals


def main():
    from drift_replay import audit_screen, finite_slopes, verify_projected_joins

    start, tick = utc(), perf_counter()
    titles, _, _ = title_inputs()
    panels = csv_panels()
    independent = physical_panels(Panel, RAW_NAMES)
    assert panels == independent
    windows = windows_for(panels, titles)
    prepared = preparation(windows, titles)
    toys = finite_slopes(make_block, allowed_slopes, 4001224)
    projected_checks = verify_projected_joins(joined, compatibility, 4001225)
    try:
        controls = run_plants(panels, titles, windows, prepared)
        print(f'{len(controls)} drift controls, {toys} small oracles replayed', flush=True)
        with packet_budget():
            eye = screen(panels, windows, prepared)
            audit_screen(independent, titles, eye)
        print('Eye local', [len(options) for options in eye['local']], 'joint', eye['scores'], flush=True)
        nulls = {method: run_nulls(panels, titles, windows, prepared, seed, method, eye['scores'])
                 for method, seed in (('shuffle', 4001222), ('rotate', 4001223))}
    except TimeoutError as error:
        write_receipt('row_drift.json', {'started': start, 'ended': utc(), 'status': 'UNKNOWN', 'reason': str(error)})
        raise
    output = {'started': start, 'ended': utc(), 'seconds': round(perf_counter() - tick, 4),
              'nominal_slope_settings': settings_totals(windows), 'toy_rows': toys, 'projected_join_oracles': projected_checks, 'controls': controls,
              'eye': {'local': [[{'window': w.address(), 'common_allowed': any(a for _, a in profiles),
                                 'private_profiles': len(profiles)} for w, profiles in options.items()]
                                for options in eye['local']],
                      'scores': eye['scores'], 'compatible_triples': {
                          law: {scope: len(matches) for scope, matches in rows.items()}
                          for law, rows in eye['matches'].items()}}, 'nulls': nulls,
              'code_sha256': {name: digest(Path(__file__).with_name(name)) for name in ('drift.py', 'drift_replay.py', 'drift_join.py')}}
    write_receipt('row_drift.json', output)


if __name__ == '__main__':
    main()
