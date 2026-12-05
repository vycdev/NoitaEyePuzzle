#!/usr/bin/env python3
"""Test a distinct doubled-L token and a folded doubled L."""

from itertools import chain, permutations, product
import json
from math import comb
import random
import time

import free_starts
import phases
import replay
import screen


FORMS = ('distinct', 'folded')
PHASES = ('fixed', 'per_clause')


def lines_with(parts, orders, form):
    replacement = 'L' if form == 'distinct' else 'l'
    lines = tuple(tuple(''.join(''.join(words[i]).replace('ll', replacement) for i in order))
                  for words, order in zip(parts, orders))
    assert tuple(map(len, lines)) == (20, 20, 20)
    return tuple(tuple('ll' if token == 'L' else token for token in line) for line in lines)


def main_grid(bodies, parts, orders, independently=False):
    report = {}
    for form, law in product(FORMS, screen.LAWS):
        lines = lines_with(parts, orders, form)
        fixed = free_starts.scan_arm(bodies, lines, 'letter', law)
        phased = phases.scan_arm(bodies, lines, 'letter', law, want_records=independently, with_context=False)
        if independently:
            assert fixed == free_starts.direct_arm(bodies, lines, 'letter', law)
            counts, named = phases.direct_arm(bodies, lines, 'letter', law)
            assert counts == phased['counts']
            assert named == [(record['starts'], record['phases']) for record in phased['records']]
        report[f'{form}/{law}'] = {'fixed': fixed, 'per_clause': phased}
    return report


def counts(report):
    return sum(len(arm['fixed']['passes']) + arm['per_clause']['counts']['passes'] for arm in report.values())


def checker(bodies, lines, geometry, law, arm):
    if arm == 'fixed':
        result = screen.grade(bodies, geometry, lines, 'letter', law)['stage']
        assert result == replay.oracle(bodies, geometry, lines, 'letter', law)[0]
        return result
    starts = tuple((screen.NAMES.index(name), ix) for name, ix in geometry.starts)
    stage, _, _ = phases.decode_fit(bodies, starts, lines, 'letter', law)
    return stage


def qualify(template, parts, identity, primary_menu):
    rng = random.Random(336517)
    receipt = []
    for form, law, phases_arm, panels in product(FORMS, screen.LAWS, PHASES, (1, 2, 3)):
        lines = lines_with(parts, identity, form)
        geometry = free_starts.draw_geometry(rng, template, len(lines[0]), panels, panels % 2, primary_menu)
        specs = screen.cell_specs(geometry, lines)
        offsets = (0, 0, 0) if phases_arm == 'fixed' else (0, *rng.sample(range(1, 83), 2))
        for _ in range(256):
            chart = screen.sample_chart(rng, chain.from_iterable(lines))
            raw = {(name, ix): screen.emit((chart[token] + offsets[leg]) % 83, ix, law)
                   for leg, _, name, ix, token in specs}
            if screen.no_extra_joins(raw, set()):
                break
        else:
            raise RuntimeError('geminate plant cap')
        positive = screen.seed_body(template, rng, raw)
        panel, start = geometry.starts[2]
        at = start + 8  # The final n of the money mill after contracting ll.
        assert lines[2][8] == 'n'
        changed = list(positive[panel])
        forbidden = set(changed[at - 1:at + 2])
        allowed = [screen.emit((rank + offsets[2]) % 83, at, law) for rank in range(83)
                   if rank not in chart.values()]
        changed[at] = rng.choice([rank for rank in allowed if rank not in forbidden])
        adverse = {**positive, panel: tuple(changed)}
        grades = [checker(body, lines, geometry, law, phases_arm) for body in (positive, adverse)]
        if phases_arm == 'per_clause':
            intended = tuple((screen.NAMES.index(name), ix) for name, ix in geometry.starts)
            for i, body in enumerate((positive, adverse)):
                observed = phases.scan_arm(body, lines, 'letter', law, want_records=True, with_context=False)
                candidate = next((row for row in observed['records'] if row['starts'] == intended), None)
                assert (candidate is not None) == (grades[i] == 'pass')
                if candidate is not None:
                    assert candidate['phases'] == offsets
        receipt.append({'form': form, 'law': law, 'phases': phases_arm, 'starts': geometry.starts,
                        'grades': grades})
    return receipt


def main():
    t0 = time.monotonic()
    template, primary_starts = screen.load_csv()
    parts = replay.independent_word_parts()
    identity = tuple(tuple(range(len(row))) for row in parts)
    primary_menu = {geometry.starts for geometry in screen.load_menu(primary_starts)}
    control = qualify(template, parts, identity, primary_menu)
    physical, _ = replay.physical()
    bodies = {name: tuple(cell[-1] for cell in physical[name]) for name in screen.NAMES}
    assert bodies == template
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in bodies.values())
    letter_lines = replay.word_lines(parts, identity, 'letter')
    assert all(any(a == b == 'l' for a, b in zip(line, line[1:])) for line in letter_lines)
    eye = main_grid(bodies, parts, identity, independently=True)
    score = counts(eye)
    source_null = [counts(main_grid(bodies, parts, orders))
                   for orders in product(*(permutations(order) for order in identity))]
    rng = random.Random(3365199)
    structure_null = [counts(main_grid(free_starts.relabel(bodies, rng), parts, identity)) for _ in range(199)]
    report = {'eye': eye, 'eye_count': score, 'plants': control,
              'charged_triples': 8 * comb(len(free_starts.complete_windows(bodies, 20, 'raw')), 3),
              'adjacent_raw_pairs': sum(len(body) - 1 for body in bodies.values()),
              'source_null': source_null, 'structure_null': structure_null,
              'source_tail': [sum(count >= score for count in source_null), len(source_null)],
              'structure_tail': [1 + sum(count >= score for count in structure_null), len(structure_null) + 1],
              'wall_seconds': time.monotonic() - t0}
    (screen.OUTPUT / 'geminate.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('eye_count', 'source_tail', 'structure_tail', 'wall_seconds')}))


if __name__ == '__main__':
    main()
