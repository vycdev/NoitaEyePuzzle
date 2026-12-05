"""W400 follow-up E: shared homophonic inverse charts with held-out transfer."""

from collections import Counter
from itertools import permutations, product
from pathlib import Path
from random import Random
from time import perf_counter

from phases import disjoint_score
from replay import physical_panels, span_for
from screen import (ANCHORS, DRAW_CAP, NAMES, NULL_COUNT, P, RAW_NAMES, TITLE_FIELDS, Panel,
                    csv_panels, digest, draw_null, fill_panel, intersections, no_double,
                    title_inputs, utc, write_receipt)


CAPS = (1, 2, 3, 4, 83)
SETTINGS = tuple(product(('stripped', 'printed_spaces'), ANCHORS, range(2)))
TRIPLES = tuple(permutations(range(9), 3))


def offered(alphabet):
    return {style: tuple(tuple(alphabet.index(c) for c in (text.replace(' ', '') if style == 'stripped' else text))
                         for _, text in TITLE_FIELDS) for style in ('stripped', 'printed_spaces')}


def inverse_for(literal, ranks):
    reader = {}
    for letter, glyph in zip(literal, ranks):
        if reader.get(glyph, letter) != letter:
            return None
        reader[glyph] = letter
    return reader


def join_inverse(a, b):
    if any(a.get(glyph, letter) != letter for glyph, letter in b.items()):
        return None
    return a | b


def observations(panels, titles, mode, advance, title_id, p):
    panel = panels[p]
    return tuple((panel.values[i] - advance * panel.rows[i]) % P
                 for i in span_for(panel, titles[title_id], mode))


def scores(matches):
    return {cap: disjoint_score({m[0] for m in matches if m[2] <= cap}) for cap in CAPS}


def screen(panels, literals):
    result = {}
    for style, mode, advance in SETTINGS:
        titles = literals[style]
        local = []
        for title_id, title in enumerate(titles):
            good = {}
            for p in range(len(panels)):
                ranks = observations(panels, titles, mode, advance, title_id, p)
                reader = inverse_for(title, ranks)
                if reader is not None:
                    good[p] = ranks, reader
            local.append(good)
        qualified = set()
        for h in range(3):
            i, j = [idx for idx in range(3) if idx != h]
            for a, b in product(local[i], local[j]):
                if a == b:
                    continue
                learned = join_inverse(local[i][a][1], local[j][b][1])
                if learned is None:
                    continue
                for c, (glyphs, inverse) in local[h].items():
                    if c in (a, b):
                        continue
                    forecast = tuple(index for index, glyph in enumerate(glyphs) if glyph in learned)
                    if len(forecast) < 6:
                        continue
                    complete = join_inverse(learned, inverse)
                    if complete is None:
                        continue
                    capacity = max(Counter(complete.values()).values())
                    args = [None] * 3
                    args[i], args[j], args[h] = a, b, c
                    qualified.add((tuple(args), h, capacity, forecast))
        result[style, mode, advance] = {'locals': [tuple(row) for row in local],
                                        'matches': qualified, 'scores': scores(qualified)}
    return result


def replay_menu(panels, literals, output):
    for (style, mode, advance), result in output.items():
        texts = literals[style]
        options = []
        for title in texts:
            local = {}
            for p, panel in enumerate(panels):
                end = len(panel.rows) - (panel.rows.count(panel.rows[-1]) if mode == 'before_last_pair' else 0)
                start = end - len(title)
                assert start >= 1
                ranks = tuple((panel.values[pos] + (83 - advance) * panel.rows[pos]) % 83 for pos in range(start, end))
                pairs = frozenset(zip(ranks, title))
                if len({glyph for glyph, _ in pairs}) == len(pairs):
                    local[p] = ranks, pairs
            options.append(local)
        assert [tuple(rows) for rows in options] == result['locals']
        verified = set()
        for trio in TRIPLES:
            if not all(p in line for p, line in zip(trio, options)):
                continue
            glyphs, pairs = zip(*(line[p] for p, line in zip(trio, options)))
            all_pairs = frozenset.union(*pairs)
            if len(all_pairs) != len({glyph for glyph, _ in all_pairs}):
                continue
            capacity = max(sum(active == letter for _, active in all_pairs) for letter in set(sum(texts, ())))
            for held, sequence in enumerate(glyphs):
                trained = set().union(*(row for i, row in enumerate(glyphs) if i != held))
                positions = tuple(i for i, rank in enumerate(sequence) if rank in trained)
                if len(positions) >= 6:
                    verified.add((trio, held, capacity, positions))
        assert verified == result['matches']
        for cap in CAPS:
            packs = {frozenset()}
            for trio in {frozenset(row[0]) for row in verified if row[2] <= cap}:
                packs.update({old | trio for old in packs if old.isdisjoint(trio)})
            assert max(map(len, packs)) // 3 == result['scores'][cap]


def codewords(titles, cap, style, special, rng):
    ordered = tuple(sorted(set(sum(titles, ()))))
    base = dict(zip(ordered, rng.sample(range(P), len(ordered))))
    if style == 'disjoint':
        pool = iter(rng.sample(range(P), sum(len(set(title)) for title in titles)))
        mappings = [dict(zip(sorted(set(title)), pool)) for title in titles]
        return tuple(tuple(mapping[letter] for letter in title) for title, mapping in zip(titles, mappings))
    replacement = rng.sample(range(P), len(ordered))
    alternative = dict(zip(ordered, replacement))
    variants = [base[special], *rng.sample(sorted(set(range(P)) - set(base.values())), cap - 1)]
    words = []
    turn = 0
    for title_id, title in enumerate(titles):
        row = []
        for letter in title:
            if style == 'crossed' and title_id == 1:
                row.append(alternative[letter])
            elif letter == special:
                row.append(variants[turn % len(variants)])
                turn += 1
            else:
                row.append(base[letter])
        words.append(tuple(row))
    return tuple(words)


def plant(panels, titles, mode, advance, cap, style, special, rng):
    chosen = rng.sample(range(len(panels)), 6)
    cohort = tuple(chosen[:3]), tuple(chosen[3:])
    for draw in range(1, DRAW_CAP + 1):
        corrected = codewords(titles, cap, style, special, rng)
        writes = [{} for _ in panels]
        for trio in cohort:
            for i, p in enumerate(trio):
                panel = panels[p]
                span = span_for(panel, titles[i], mode)
                writes[p] = {pos: (glyph + advance * panel.rows[pos]) % P for glyph, pos in zip(corrected[i], span)}
        if not all(no_double(tuple(row.values())) for row in writes):
            continue
        result = tuple(fill_panel(panel, values, rng) for panel, values in zip(panels, writes))
        for trio in cohort:
            assert tuple(observations(result, titles, mode, advance, i, p) for i, p in enumerate(trio)) == corrected
        if style != 'crossed':
            reader = dict(zip(sum(corrected, ()), sum(titles, ())))
            assert tuple(tuple(reader[glyph] for glyph in row) for row in corrected) == titles
        if style == 'disjoint':
            assert not any(set(corrected[i]) & set(corrected[j]) for i, j in ((0, 1), (0, 2), (1, 2)))
        return result, cohort, draw
    raise RuntimeError(f'Homophone chart draw cap reached for {style}, cap {cap}')


def controls(panels, literals, alphabet):
    rng = Random(4001251)
    outputs = []
    for i, setting in enumerate(SETTINGS):
        style, mode, advance = setting
        cases = [('same', cap) for cap in (2, 3, 4)] + [('crossed', 1), ('disjoint', 1)]
        cases += [('crossed', 1)] if i % 2 == 0 else [('disjoint', 1)]
        for recipe, cap in cases:
            packet, cohort, draws = plant(panels, literals[style], mode, advance, cap, recipe, alphabet.index('S'), rng)
            result = screen(packet, literals)
            replay_menu(packet, literals, result)
            selected = [match for match in result[setting]['matches'] if match[0] in cohort]
            if recipe == 'same':
                assert len(selected) == 6 and all(item[2] == cap for item in selected)
            if recipe == 'disjoint':
                assert len(selected) == 0
            outputs.append({'kind': recipe, 'cap': cap, 'setting': setting, 'draws': draws,
                            'designated_forecasts': len(selected), 'menu_scores': aggregate_scores(result)})
    return outputs


def aggregate_scores(rows):
    return {cap: max(item['scores'][cap] for item in rows.values()) for cap in CAPS}


def run_nulls(panels, literals, method, seed, observed):
    max_width = max(map(len, literals['printed_spaces']))
    groups = tuple(intersections(panel, max_width) for panel in panels)
    rng = Random(seed)
    reference = {cap: Counter() for cap in CAPS}
    tries = Counter()
    for _ in range(NULL_COUNT):
        packets = tuple(draw_null(panel, by_row, rng, method) for panel, by_row in zip(panels, groups))
        deck = tuple(row[0] for row in packets)
        tries.update(row[1] for row in packets)
        for original, new, positions in zip(panels, deck, groups):
            assert original.values[:positions[0][0]] == new.values[:positions[0][0]]
            for cells in positions:
                a = tuple(original.values[i] for i in cells)
                b = tuple(new.values[i] for i in cells)
                assert Counter(a) == Counter(b)
                if method == 'rotate':
                    assert any(a[i:] + a[:i] == b for i in range(len(a)))
        scored = screen(deck, literals)
        replay_menu(deck, literals, scored)
        for cap, score in aggregate_scores(scored).items():
            reference[cap][score] += 1
    return {'menu_maxima': reference, 'draws': tries, 'denominator': NULL_COUNT + 1,
            'inclusive_numerators': {cap: 1 + sum(n for k, n in reference[83].items() if k >= observed[cap])
                                     for cap in CAPS}}


def released_eye(panels, literals, alphabet, results):
    output = []
    for setting, data in results.items():
        style, mode, advance = setting
        hits = []
        titles = literals[style]
        for trio, holdout, cap, forecast in sorted(data['matches']):
            offered_glyphs = tuple(observations(panels, titles, mode, advance, i, p) for i, p in enumerate(trio))
            reader = dict(zip(sum(offered_glyphs, ()), sum(titles, ())))
            recovered = tuple(reader[glyph] for glyph in offered_glyphs[holdout])
            assert recovered == titles[holdout]
            for i, p in enumerate(trio):
                panel = panels[p]
                positions = span_for(panel, titles[i], mode)
                assert all(reader[glyph] == letter and (glyph + advance * panel.rows[pos]) % P == panel.values[pos]
                           for pos, glyph, letter in zip(positions, offered_glyphs[i], titles[i]))
            hits.append({'panels': [NAMES[p] for p in trio], 'holdout': holdout, 'minimum_cap': cap,
                         'read_holdout': ''.join(alphabet[letter] for letter in recovered),
                         'forecast_indices': forecast})
        output.append({'setting': setting, 'local_panel_counts': list(map(len, data['locals'])),
                       'scores': data['scores'], 'hits': hits})
    return output


def main():
    start, tick = utc(), perf_counter()
    _, alphabet, _ = title_inputs()
    literals = offered(alphabet)
    panels = csv_panels()
    independent = physical_panels(Panel, RAW_NAMES)
    assert independent == panels
    plants = controls(panels, literals, alphabet)
    eye = screen(panels, literals)
    replay_menu(independent, literals, eye)
    aggregates = aggregate_scores(eye)
    print('Eye homophone disjoint scores', aggregates, flush=True)
    nulls = {method: run_nulls(panels, literals, method, seed, aggregates)
             for method, seed in (('shuffle', 4001252), ('rotate', 4001253))}
    write_receipt('homophonic_titles.json', {'started': start, 'ended': utc(), 'seconds': round(perf_counter() - tick, 4),
                                            'nominal_forecasts': len(SETTINGS) * len(TRIPLES) * 3,
                                            'caps': CAPS, 'controls': plants, 'eye_scores': aggregates,
                                            'eye': released_eye(panels, literals, alphabet, eye), 'nulls': nulls,
                                            'code_sha256': digest(Path(__file__))})


if __name__ == '__main__':
    main()
