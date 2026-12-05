"""W400 follow-up F: joint homophonic tile forecasts with short trailing slack."""

from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from random import Random
from time import perf_counter

from homophones import SETTINGS, codewords, inverse_for, offered
from phases import disjoint_score
from replay import physical_panels, span_for
from screen import (DRAW_CAP, NAMES, P, RAW_NAMES, Panel, csv_panels, digest, draw_null,
                    fill_panel, intersections, no_double, title_inputs, utc, write_receipt)


OFFSETS = tuple(range(4))
CAPS = (4, 83)
NULL_COUNT = 199


@dataclass(frozen=True)
class Span:
    panel: int
    slack: int
    glyphs: tuple
    occupied: int
    by_letter: dict


def candidates(panels, titles, mode, advance):
    groups = []
    for title in titles:
        slots = []
        for p, panel in enumerate(panels):
            base = span_for(panel, title, mode)
            for slack in OFFSETS:
                assert base.start >= slack + 1
                values = tuple((panel.values[i - slack] - advance * panel.rows[i - slack]) % P for i in base)
                inverse = inverse_for(title, values)
                if inverse is None:
                    continue
                mask = 0
                letters = {}
                for glyph, letter in inverse.items():
                    mask |= 1 << glyph
                    letters[letter] = letters.get(letter, 0) | (1 << glyph)
                slots.append(Span(p, slack, values, mask, letters))
        groups.append(tuple(slots))
    return groups


def compatible(left, right):
    if left.panel == right.panel:
        return False
    shared = left.occupied & right.occupied
    if shared == 0:
        return True
    same = 0
    for letter, glyphs in left.by_letter.items():
        same |= glyphs & right.by_letter.get(letter, 0)
    return same == shared


def join_triples(a, b, c):
    first_second = tuple(tuple(j for j, right in enumerate(b) if compatible(left, right)) for left in a)
    first_third = tuple({k for k, right in enumerate(c) if compatible(left, right)} for left in a)
    second_third = tuple({k for k, right in enumerate(c) if compatible(left, right)} for left in b)
    for i, js in enumerate(first_second):
        for j in js:
            for k in first_third[i] & second_third[j]:
                yield a[i], b[j], c[k]


def matches_for(candidates_by_title):
    matches = set()
    for triple in join_triples(*candidates_by_title):
        found = []
        for h, row in enumerate(triple):
            a, b = [span for i, span in enumerate(triple) if i != h]
            taught = a.occupied | b.occupied
            present = tuple(i for i, glyph in enumerate(row.glyphs) if taught & (1 << glyph))
            if len(present) >= 6:
                found.append((h, present))
        if not found:
            continue
        groups = {}
        for row in triple:
            for letter, labels in row.by_letter.items():
                groups[letter] = groups.get(letter, 0) | labels
        capacity = max(bin(values).count('1') for values in groups.values())
        assignment = tuple((span.panel, span.slack) for span in triple)
        for holdout, present in found:
            matches.add((assignment, holdout, capacity, present))
    return matches


def summarize(hits):
    scores = {}
    for cap in CAPS:
        qualified = {entry[0] for entry in hits if entry[2] <= cap}
        separate = disjoint_score({tuple(p for p, _ in cohort) for cohort in qualified})
        common = max(disjoint_score({tuple(p for p, _ in cohort) for cohort in qualified
                                      if all(offset == slack for _, offset in cohort)}) for slack in OFFSETS)
        scores[cap] = {'private': separate, 'shared': common}
    return scores


def run_menu(panels, literals):
    output = {}
    for style, mode, advance in SETTINGS:
        options = candidates(panels, literals[style], mode, advance)
        exact = matches_for(options)
        output[style, mode, advance] = {'local': [len(row) for row in options], 'matches': exact,
                                        'scores': summarize(exact)}
    return output


def replay_menu(panels, literals, output):
    for (style, mode, law), row in output.items():
        proposals = []
        for title in literals[style]:
            lines = {}
            for p, panel in enumerate(panels):
                end = len(panel.rows) if mode == 'end' else len(panel.rows) - panel.rows.count(panel.rows[-1])
                for slack in OFFSETS:
                    physical = range(end - slack - len(title), end - slack)
                    assert physical.start >= 1
                    ranks = tuple((panel.values[pos] + (P - law) * panel.rows[pos]) % P for pos in physical)
                    relation = frozenset(zip(ranks, title))
                    labels = frozenset(ranks)
                    if len(relation) == len(labels):
                        lines[p, slack] = relation, labels, ranks
            proposals.append(lines)
        assert [len(options) for options in proposals] == row['local']
        good = {}
        for i, j in ((0, 1), (0, 2), (1, 2)):
            links = {}
            for a, (a_pairs, a_labels, _) in proposals[i].items():
                links[a] = {b for b, (b_pairs, b_labels, _) in proposals[j].items()
                            if a[0] != b[0] and len(a_pairs & b_pairs) == len(a_labels & b_labels)}
            good[i, j] = links
        observed = set()
        for a, a_links in good[0, 1].items():
            for b in a_links:
                for c in good[0, 2][a].intersection(good[1, 2][b]):
                    assignment = a, b, c
                    fields = tuple(proposals[i][offset] for i, offset in enumerate(assignment))
                    forecast = []
                    for h, (_, _, ranks) in enumerate(fields):
                        credit = frozenset.union(*(line[1] for i, line in enumerate(fields) if i != h))
                        positions = tuple(i for i, rank in enumerate(ranks) if rank in credit)
                        if len(positions) >= 6:
                            forecast.append((h, positions))
                    if forecast:
                        listed = frozenset.union(*(line[0] for line in fields))
                        ch = max(Counter(letter for _, letter in listed).values())
                        observed.update((assignment, h, ch, idx) for h, idx in forecast)
        assert observed == row['matches']
        for cap in CAPS:
            for rule in ('private', 'shared'):
                maxima = []
                for slack in (OFFSETS if rule == 'shared' else (None,)):
                    panels_used = {frozenset()}
                    for labels, _, capacity, _ in observed:
                        if capacity > cap or (slack is not None and any(o != slack for _, o in labels)):
                            continue
                        group = frozenset(p for p, _ in labels)
                        panels_used.update({pack | group for pack in panels_used if pack.isdisjoint(group)})
                    maxima.append(max(map(len, panels_used)) // 3)
                assert max(maxima) == row['scores'][cap][rule]


def aggregate(output):
    return {cap: {rule: max(data['scores'][cap][rule] for data in output.values())
                  for rule in ('shared', 'private')} for cap in CAPS}


def plant(panels, titles, mode, law, kind, letter, rng):
    ids = rng.sample(range(len(panels)), 6)
    slack = rng.choices(OFFSETS, k=6)
    for segment in (0, 3):
        if len(set(slack[segment:segment + 3])) == 1:
            slack[segment] = (slack[segment] + 1) % len(OFFSETS)
    fitted = tuple(zip(ids, slack))
    intended = fitted[:3], fitted[3:]
    for draw in range(1, DRAW_CAP + 1):
        words = codewords(titles, 3 if kind == 'same' else 1, kind, letter, rng)
        writes = [{} for _ in panels]
        for triple in intended:
            for title_id, (p, gap) in enumerate(triple):
                panel = panels[p]
                cells = span_for(panel, titles[title_id], mode)
                writes[p] = {pos - gap: (g + law * panel.rows[pos - gap]) % 83
                             for pos, g in zip(cells, words[title_id])}
        if not all(no_double(tuple(row.values())) for row in writes):
            continue
        packet = tuple(fill_panel(panel, values, rng) for panel, values in zip(panels, writes))
        for triple in intended:
            for i, (p, gap) in enumerate(triple):
                cells = span_for(packet[p], titles[i], mode)
                assert tuple((packet[p].values[pos - gap] - law * packet[p].rows[pos - gap]) % P
                             for pos in cells) == words[i]
        return packet, intended, draw
    raise RuntimeError(f'Separator plant draw capped for {kind}')


def run_plants(panels, literals, alphabet):
    rng = Random(4001261)
    output = []
    for i, setting in enumerate(SETTINGS):
        style, mode, law = setting
        arms = ['same'] * 3 + ['crossed', 'disjoint', 'crossed' if i % 2 == 0 else 'disjoint']
        for arm in arms:
            packet, intended, draws = plant(panels, literals[style], mode, law, arm, alphabet.index('S'), rng)
            computed = run_menu(packet, literals)
            replay_menu(packet, literals, computed)
            hits = [entry for entry in computed[setting]['matches'] if entry[0] in intended]
            if arm == 'same':
                assert len(hits) == 6 and all(item[2] == 3 for item in hits)
            if arm == 'disjoint':
                assert not hits
            output.append({'kind': arm, 'setting': setting, 'draws': draws,
                           'designated_forecasts': len(hits), 'scores': aggregate(computed)})
    return output


def run_nulls(panels, literals, score, method, seed):
    max_width = max(map(len, literals['printed_spaces'])) + max(OFFSETS)
    groups = tuple(intersections(panel, max_width) for panel in panels)
    maxima = {cap: {rule: Counter() for rule in ('private', 'shared')} for cap in CAPS}
    r = Random(seed)
    draws = Counter()
    for _ in range(NULL_COUNT):
        shuffles = tuple(draw_null(panel, cells, r, method) for panel, cells in zip(panels, groups))
        packet = tuple(entry[0] for entry in shuffles)
        draws.update(entry[1] for entry in shuffles)
        for original, permuted, by_row in zip(panels, packet, groups):
            assert original.values[:by_row[0][0]] == permuted.values[:by_row[0][0]]
            for cells in by_row:
                before = [original.values[i] for i in cells]
                after = [permuted.values[i] for i in cells]
                assert Counter(before) == Counter(after)
                if method == 'rotate':
                    assert any(after == before[i:] + before[:i] for i in range(len(before)))
        results = run_menu(packet, literals)
        replay_menu(packet, literals, results)
        for cap, rules in aggregate(results).items():
            for rule, value in rules.items():
                maxima[cap][rule][value] += 1
    joint = maxima[83]['private']
    numerator = {cap: {rule: 1 + sum(n for k, n in joint.items() if k >= observed)
                       for rule, observed in results.items()} for cap, results in score.items()}
    return {'menu_maxima': maxima, 'inclusive_numerators': numerator, 'inclusive_denominator': NULL_COUNT + 1,
            'draws': draws}


def released_eye(panels, literals, alphabet, results):
    output = []
    for setting, data in results.items():
        style, mode, advance = setting
        titles = literals[style]
        witnesses = []
        for triple, holdout, cap, forecast in sorted(data['matches']):
            spans = tuple(tuple(i - gap for i in span_for(panels[p], titles[t], mode))
                          for t, (p, gap) in enumerate(triple))
            corrected = tuple(tuple((panels[p].values[i] - advance * panels[p].rows[i]) % P for i in cells)
                              for (p, _), cells in zip(triple, spans))
            reader = dict(zip(sum(corrected, ()), sum(titles, ())))
            for t, ((p, _), cells) in enumerate(zip(triple, spans)):
                assert all(reader[g] == letter and (g + advance * panels[p].rows[i]) % P == panels[p].values[i]
                           for g, letter, i in zip(corrected[t], titles[t], cells))
            held = ''.join(alphabet[reader[g]] for g in corrected[holdout])
            witnesses.append({'placement': [[NAMES[p], gap] for p, gap in triple],
                              'holdout': holdout, 'minimum_cap': cap,
                              'held_text': held, 'forecast_offsets': forecast})
        output.append({'setting': setting, 'local': data['local'], 'scores': data['scores'],
                       'witness_count': len(witnesses), 'witness_examples': witnesses[:64]})
    return output


def main():
    start, tick = utc(), perf_counter()
    _, alphabet, _ = title_inputs()
    literals = offered(alphabet)
    panels = csv_panels()
    independent = physical_panels(Panel, RAW_NAMES)
    assert independent == panels
    plants = run_plants(panels, literals, alphabet)
    result = run_menu(panels, literals)
    replay_menu(independent, literals, result)
    observed = aggregate(result)
    print('Eye separator scores', observed, flush=True)
    references = {method: run_nulls(panels, literals, observed, method, seed)
                  for method, seed in (('shuffle', 4001262), ('rotate', 4001263))}
    write_receipt('homophonic_separator.json', {'started': start, 'ended': utc(), 'seconds': round(perf_counter() - tick, 4),
                                               'nominal_forecasts': 774144, 'eye_scores': observed,
                                               'eye': released_eye(panels, literals, alphabet, result),
                                               'plants': plants, 'nulls': references,
                                               'code_sha256': digest(Path(__file__))})


if __name__ == '__main__':
    main()
