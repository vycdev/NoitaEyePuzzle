"""W400 follow-up C: exact damage bounds for fixed and permissive row charts."""

from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, permutations, product
from pathlib import Path
from random import Random
from time import perf_counter

from phases import SCOPES, disjoint_score, native_groups, trio_scope, windows_for
from replay import physical_panels, span_for
from screen import (NAMES, P, RAW_NAMES, ROOT, SETTINGS, Panel, build_plant, csv_panels, digest,
                    draw_null, intersections, no_double, title_inputs, utc, write_receipt)


NULLS = 199
PARTITIONS = ROOT / 'scripts/work/W368/partitions.py'
# Load the unchanged W368 assignment routines without invoking its item-specific runner.
SPEC = spec_from_file_location('w368_partitions', PARTITIONS)
MATCHING = module_from_spec(SPEC)
SPEC.loader.exec_module(MATCHING)


def debt(letters, ranks, audit=False):
    cost = sum(len_side - kept for len_side, kept in component_gains(letters, ranks))
    if audit:
        assert cost == len(letters) - MATCHING.hungarian_gain(MATCHING.contingency(letters, ranks))
        assert cost == len(letters) - MATCHING.mincost_gain(letters, ranks)
    return cost


def component_gains(letters, ranks):
    """Split the weighted bipartite graph into small independent matchings."""
    left, right = defaultdict(Counter), defaultdict(set)
    for letter, glyph in zip(letters, ranks):
        left[letter][glyph] += 1
        right[glyph].add(letter)
    unseen = set(left)
    while unseen:
        root = unseen.pop()
        frontier = [root]
        observed = set()
        for letter in frontier:
            for glyph in left[letter]:
                if glyph in observed:
                    continue
                observed.add(glyph)
                fresh = right[glyph] & unseen
                unseen.difference_update(fresh)
                frontier.extend(fresh)
        size = sum(sum(left[letter].values()) for letter in frontier)
        if len(frontier) == 1:
            gain = max(left[root].values())
        elif len(observed) == 1:
            glyph = next(iter(observed))
            gain = max(left[letter][glyph] for letter in frontier)
        else:
            gain = MATCHING.hungarian_gain([[left[letter][glyph] for glyph in observed] for letter in frontier])
        yield size, gain


def acceptable_damage(titles, corrected, audit=False):
    letters = sum(titles, ())
    symbols = sum(corrected, ())
    errors = tuple(title_id for title_id, title in enumerate(titles) for _ in title)
    conflicts = tuple((i, j) for i, j in combinations(range(len(letters)), 2)
                      if (letters[i] == letters[j]) != (symbols[i] == symbols[j]))

    def cover(mask, removed):
        edge = next((edge for edge in conflicts if all(pos not in removed for pos in edge)), None)
        if edge is None:
            return True
        return any(cover(mask | (1 << errors[pos]), removed | {pos})
                   for pos in edge if not mask & (1 << errors[pos]))

    acceptable = cover(0, set())
    if audit:
        ranges = []
        start = 0
        for title in titles:
            ranges.append([None, *range(start, start + len(title))])
            start += len(title)
        literal = any(all(i in omit or j in omit for i, j in conflicts) for omit in product(*ranges))
        assert acceptable == literal
    return acceptable


def fixed_symbols(panel, tail_title, step, mode):
    return tuple((panel.values[i] - step * panel.rows[i]) % P for i in span_for(panel, tail_title, mode))


def fixed_audit(panels, titles, exhaustive=False):
    full_literal = sum(titles, ())
    outputs = {}
    for step, mode in SETTINGS:
        corrected = [[fixed_symbols(panel, title, step, mode) for panel in panels] for title in titles]
        local = [[debt(title, ranks, exhaustive) for ranks in blocks] for title, blocks in zip(titles, corrected)]
        plan = sorted((sum(local[i][j] for i, j in enumerate(ids)), ids, all(local[i][j] <= 1 for i, j in enumerate(ids)))
                      for ids in permutations(range(len(panels)), len(titles)))
        near = set()
        best = len(full_literal)
        evaluated = 0
        distribution = Counter()
        for bound, ids, local_bound in plan:
            if not exhaustive and bound > max(best, 3):
                break
            if not exhaustive and bound >= best and not local_bound:
                continue
            chosen = tuple(corrected[i][j] for i, j in enumerate(ids))
            total = debt(full_literal, sum(chosen, ()), exhaustive)
            assert total >= bound
            evaluated += 1
            distribution[total] += 1
            best = min(total, best)
            if total <= 3 and local_bound and acceptable_damage(titles, chosen, exhaustive):
                near.add(ids)
        outputs[f'{step}:{mode}'] = {'local': local, 'min_pooled': best, 'evaluated': evaluated,
                                     'pooled_distribution_over_evaluated': distribution,
                                     'bounded_joins': len(near), 'score': disjoint_score(near)}
    return outputs


def row_plans(windows, titles):
    plans = []
    for options in windows:
        descriptors = []
        for span in options:
            literal = titles[span.title]
            groups = tuple((cell[0], cell[-1] + 1, literal[cell[0] - span.start:cell[-1] + 1 - span.start])
                           for cell in span.groups)
            descriptors.append((span, groups))
        plans.append(tuple(descriptors))
    return tuple(plans)


def private_row_audit(panels, plans, exhaustive=False):
    evidence = []
    for options in plans:
        observations = []
        for window, groups in options:
            body = panels[window.panel].values
            count = sum(debt(letters, body[a:b], exhaustive) for a, b, letters in groups)
            observations.append((window, count))
        evidence.append(observations)

    by_scope = {}
    for scope in SCOPES:
        near = set()
        best = sum(max(count for _, count in options) for options in evidence)
        rules = ('end', 'before_last_pair') if scope == 'anchors' else (scope,)
        for placement_rule in rules:
            lows = []
            for options in evidence:
                candidates = {}
                for window, count in options:
                    if (placement_rule == 'suffix' or (placement_rule == 'terminal' and window.terminal)
                            or window.anchor == placement_rule):
                        candidates[window.panel] = min(count, candidates.get(window.panel, count))
                lows.append(candidates)
            for panels_ids in permutations(range(len(panels)), len(lows)):
                distances = [lows[i][panel_id] for i, panel_id in enumerate(panels_ids)]
                best = min(best, sum(distances))
                if max(distances) <= 1:
                    near.add(panels_ids)
        by_scope[scope] = {'minimum_distinct_panel_sum': best, 'bounded_panel_assignments': len(near),
                           'score': disjoint_score(near)}
    return {'scopes': by_scope,
            'local_distances': [Counter(count for _, count in options) for options in evidence],
            'local_with_at_most_one': [[window.address() for window, count in options if count <= 1]
                                       for options in evidence]}


def verify_toys(titles, rng):
    for case in range(128):
        head = tuple(tuple(rng.randrange(4) for _ in range(rng.randint(1, 3))) for _ in range(3))
        tail = tuple(tuple(rng.randrange(5) for _ in field) for field in head)
        a, b = sum(head, ()), sum(tail, ())
        assert debt(a, b, True) == len(a) - MATCHING.brute_kept(a, b, True)
        acceptable_damage(head, tail, True)
    # The complete case set includes titles of differing widths, as in the actual scan.
    assert tuple(map(len, titles)) == (16, 18, 11)
    return 128


def every_control(panels, titles):
    pos_rng, neg_rng = Random(4001231), Random(4001232)
    controls = []
    for case in range(36):
        step, mode = SETTINGS[case % len(SETTINGS)]
        style, rng = ('same', pos_rng) if case < 24 else ('split', neg_rng)
        raised = case // 6 if style == 'same' else 0
        packet, cohort, _, _, _ = build_plant(panels, titles, step, mode, style, case, rng)
        data = list(packet)
        for triple in cohort:
            all_codes = [fixed_symbols(packet[p], titles[i], step, mode) for i, p in enumerate(triple)]
            forbidden = set().union(*all_codes)
            for i in rng.sample(range(3), raised):
                p = triple[i]
                panel = packet[p]
                literal = titles[i]
                span = span_for(panel, literal, mode)
                choices = [k for k, letter in enumerate(literal) if literal.count(letter) >= 2]
                offset = rng.choice(choices)
                position = span[offset]
                replacement = next(rank for rank in range(P) if rank not in forbidden and all(
                    (rank + step * panel.rows[position]) % P != panel.values[j]
                    for j in (position - 1, position + 1) if 0 <= j < len(panel.values)))
                forbidden.add(replacement)
                body = list(panel.values)
                body[position] = (replacement + step * panel.rows[position]) % P
                assert no_double(body)
                data[p] = panel.with_values(body)
        measured = []
        for triple in cohort:
            codes = tuple(fixed_symbols(data[p], titles[i], step, mode) for i, p in enumerate(triple))
            local = [debt(title, ranks, True) for title, ranks in zip(titles, codes)]
            combined = debt(sum(titles, ()), sum(codes, ()), True)
            if style == 'same':
                assert combined == raised and sum(local) == raised
                assert acceptable_damage(titles, codes, True)
            else:
                assert combined > 0 and not any(local)
            measured.append({'local': local, 'pooled': combined,
                             'bounded': acceptable_damage(titles, codes, True)})
        controls.append({'kind': style, 'altered_per_triple': raised, 'mode': mode, 'step': step, 'pairs': measured})
    return controls


def run_nulls(panels, titles, plans, eye, method, seed, model):
    rng = Random(seed)
    groups = tuple(intersections(panel, max(map(len, titles))) if model == 'fixed' else native_groups(panel)
                   for panel in panels)
    minima = Counter()
    scores = Counter()
    draws = Counter()
    for case in range(NULLS):
        permuted = [draw_null(panel, by_row, rng, method) for panel, by_row in zip(panels, groups)]
        packet = tuple(p[0] for p in permuted)
        draws.update(p[1] for p in permuted)
        for original, changed, by_row in zip(panels, packet, groups):
            assert original.values[:by_row[0][0]] == changed.values[:by_row[0][0]]
            for cells in by_row:
                lhs, rhs = [tuple(panel.values[i] for i in cells) for panel in (original, changed)]
                assert Counter(lhs) == Counter(rhs)
                if method == 'rotate':
                    assert any(rhs == lhs[i:] + lhs[:i] for i in range(len(lhs)))
        if model == 'fixed':
            stats = fixed_audit(packet, titles)
            if case == 0:
                reference = fixed_audit(packet, titles, exhaustive=True)
                assert all((row['min_pooled'], row['score']) == (reference[k]['min_pooled'], reference[k]['score'])
                           for k, row in stats.items())
            minimum = min(row['min_pooled'] for row in stats.values())
            maximum = max(row['score'] for row in stats.values())
        else:
            stats = private_row_audit(packet, plans, exhaustive=(case == 0))
            minimum = stats['scopes']['suffix']['minimum_distinct_panel_sum']
            maximum = stats['scopes']['suffix']['score']
        minima[minimum] += 1
        scores[maximum] += 1
    return {'minimum_histogram': minima, 'disjoint_histogram': scores, 'draws': draws,
            'inclusive_lower_numerator': 1 + sum(n for k, n in minima.items() if k <= eye),
            'inclusive_denominator': NULLS + 1}


def main():
    start, tick = utc(), perf_counter()
    titles, _, _ = title_inputs()
    panels = csv_panels()
    assert physical_panels(Panel, RAW_NAMES) == panels
    plans = row_plans(windows_for(panels, titles), titles)
    tests = verify_toys(titles, Random(4001237))
    controls = every_control(panels, titles)
    fixed = fixed_audit(panels, titles, exhaustive=True)
    private = private_row_audit(panels, plans, exhaustive=True)
    print('Eye fixed minimum', min(r['min_pooled'] for r in fixed.values()), 'private minimum',
          private['scopes']['suffix']['minimum_distinct_panel_sum'], flush=True)
    nulls = {model: {} for model in ('fixed', 'private')}
    for model, method, seed in (('fixed', 'shuffle', 4001233), ('fixed', 'rotate', 4001234),
                                ('private', 'shuffle', 4001235), ('private', 'rotate', 4001236)):
        target = min(row['min_pooled'] for row in fixed.values()) if model == 'fixed' else private['scopes']['suffix']['minimum_distinct_panel_sum']
        nulls[model][method] = run_nulls(panels, titles, plans, target, method, seed, model)
        print(f'{model} {method} null complete', flush=True)
    write_receipt('glyph_damage.json', {'started': start, 'ended': utc(), 'seconds': round(perf_counter() - tick, 4),
                                       'eye_fixed': fixed, 'eye_private': private, 'nulls': nulls,
                                       'tiny_controls': tests, 'controls': controls,
                                       'source_sha256': {str(PARTITIONS.relative_to(ROOT)): digest(PARTITIONS),
                                                         Path(__file__).name: digest(Path(__file__))}})


if __name__ == '__main__':
    main()
