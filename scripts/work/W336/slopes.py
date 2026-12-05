#!/usr/bin/env python3
"""Exhaust all 83 common slopes for the Sampo three-phase compatibility test."""

from collections import Counter, defaultdict
from itertools import chain, permutations, product
from math import comb
import json
import random
import time

import free_starts
import phases
import replay
import screen


INVERSE = tuple(0 if i == 0 else pow(i, -1, 83) for i in range(83))
ANY = 83
NONE = -1


def slope_constraint(delta, stride):
    """Solve delta = stride × slope in F83."""
    if stride % 83:
        return delta * INVERSE[stride % 83] % 83
    return ANY if delta % 83 == 0 else NONE


def precorrect(bodies, slope):
    return {name: tuple((rank - slope * ix) % 83 for ix, rank in enumerate(body))
            for name, body in bodies.items()}


def syllable_candidates(bodies, lines):
    raw_windows = free_starts.complete_windows(bodies, 8, 'raw')
    anchor = [line.index('myl') for line in lines]
    following = [line.index('lyn') for line in lines]
    first_on, second_on = lines[0].index('on'), lines[1].index('on')
    second_hen, third_hen = lines[1].index('hen'), lines[2].index('hen')
    assert all(following[i] == anchor[i] + 1 for i in range(3))
    on_stride = (second_on - anchor[1]) - (first_on - anchor[0])
    hen_stride = (third_hen - anchor[2]) - (second_hen - anchor[1])
    salt, money = defaultdict(list), defaultdict(list)
    for start, raw in raw_windows:
        salt_base, money_base = raw[anchor[1]], raw[anchor[2]]
        salt[(raw[following[1]] - salt_base) % 83].append((start, raw, raw[second_on] - salt_base,
                                                           raw[second_hen] - salt_base))
        money[(raw[following[2]] - money_base) % 83].append((start, raw, raw[third_hen] - money_base))
    source = replay.signature(tuple(chain.from_iterable(lines)))
    displacement = [tuple(j - first for j in range(8)) for first in anchor]
    for left_at, left in raw_windows:
        base = left[anchor[0]]
        end = (left[following[0]] - base) % 83
        relative_on = left[first_on] - base
        for mid_at, middle, middle_on, middle_hen in salt[end]:
            if left_at >= mid_at:
                continue
            first_slope = slope_constraint(middle_on - relative_on, on_stride)
            if first_slope == NONE:
                continue
            for right_at, right, right_hen in money[end]:
                if mid_at >= right_at:
                    continue
                second_slope = slope_constraint(right_hen - middle_hen, hen_stride)
                if second_slope == NONE or (first_slope != ANY and second_slope != ANY and first_slope != second_slope):
                    continue
                pinned = min(first_slope, second_slope)
                for slope in range(83) if pinned == ANY else (pinned,):
                    chart_coordinates = tuple(
                        (raw[j] - raw[anchor[leg]] - slope * difference) % 83
                        for leg, raw in enumerate((left, middle, right))
                        for j, difference in enumerate(displacement[leg])
                    )
                    if replay.signature(chart_coordinates) == source:
                        yield slope, (left_at, mid_at, right_at)


def feasible_letter_slopes(bodies, lines):
    raw_windows = free_starts.complete_windows(bodies, 21, 'raw')
    by_line = []
    for line in lines:
        partition = replay.signature(line)
        last, first = next((ix, representative) for ix, representative in enumerate(partition) if ix != representative)
        admitted = set()
        for _, raw in raw_windows:
            slope = (raw[last] - raw[first]) * INVERSE[last - first] % 83
            if replay.signature((value - slope * j) % 83 for j, value in enumerate(raw)) == partition:
                admitted.add(slope)
        by_line.append(admitted)
    return set.intersection(*by_line)


def records_for(bodies, lines, unit, save_records):
    hits = []
    counts = Counter()
    corrected = {}
    if unit == 'syllable':
        candidates = sorted(syllable_candidates(bodies, lines))
        for slope, starts in candidates:
            counts[slope] += 1
    else:
        candidates = []
        for slope in sorted(feasible_letter_slopes(bodies, lines)):
            fixed = precorrect(bodies, slope)
            result = phases.scan_arm(fixed, lines, unit, 'raw', want_records=save_records)
            if result['counts']['passes']:
                counts[slope] += result['counts']['passes']
            hits.extend((slope, record) for record in result['records'])
    if save_records and unit == 'syllable':
        for slope, starts in candidates:
            if slope not in corrected:
                corrected[slope] = precorrect(bodies, slope)
            charted = corrected[slope]
            result, offsets, tested = phases.decode_fit(charted, starts, lines, unit, 'raw')
            assert result == 'pass'
            chart = {}
            for (panel, start), line, phase in zip(starts, lines, offsets):
                raw = bodies[screen.NAMES[panel]]
                for j, token in enumerate(line):
                    true_value = (raw[start + j] - slope * (start + j) - phase) % 83
                    assert chart.setdefault(token, true_value) == true_value
            context, context_forecasts = phases.context_grade(charted, starts, lines, chart, offsets[2],
                                                               unit, 'raw', phases.context_source(unit))
            hits.append((slope, {'starts': starts, 'phases': offsets, 'forecasts': tested,
                                 'context': context, 'context_forecasts': context_forecasts}))
    return counts, hits


def catalog(bodies, parts, orders, want_records=False):
    return {unit: records_for(bodies, replay.word_lines(parts, orders, unit), unit, want_records)
            for unit in screen.UNITS}


def total(catalogue):
    return sum(sum(counts.values()) for counts, _ in catalogue.values())


def replay_every_slope(physical, parts, orders, eye):
    bodies = {name: tuple(cell[-1] for cell in physical[name]) for name in screen.NAMES}
    for unit in screen.UNITS:
        lines = replay.word_lines(parts, orders, unit)
        counts, records = eye[unit]
        for slope in range(83):
            rebuilt = precorrect(bodies, slope)
            alternate = phases.scan_arm(rebuilt, lines, unit, 'raw', want_records=True)
            assert alternate['counts']['passes'] == counts[slope]
            assert [record for b, record in records if b == slope] == alternate['records']
        for slope, row in records:
            by_token = {}
            for (panel, start), phase, line in zip(row['starts'], row['phases'], lines):
                for j, token in enumerate(line):
                    _, digits, value = physical[screen.NAMES[panel]][start + j]
                    offset = slope * (start + j) + phase
                    corrected = (value - offset) % 83
                    assert by_token.setdefault(token, corrected) == corrected
                    re_emission = (by_token[token] + offset) % 83
                    assert re_emission == int(digits, 5)


def controls(template, parts, identity, primary_menu):
    rng = random.Random(336411)
    records = []
    for unit, groups, trial in product(screen.UNITS, (1, 2, 3), range(4)):
        lines = replay.word_lines(parts, identity, unit)
        geometry = free_starts.draw_geometry(rng, template, len(lines[0]), groups, trial % 2, primary_menu)
        starts = tuple((screen.NAMES.index(name), ix) for name, ix in geometry.starts)
        slope = rng.randint(2, 82)
        offsets = (0, *rng.sample(range(1, 83), 2))
        specs = screen.cell_specs(geometry, lines)
        for _ in range(256):
            chart = screen.sample_chart(rng, chain.from_iterable(lines))
            fixed = {(name, ix): (chart[token] + slope * ix + offsets[leg]) % 83
                     for leg, _, name, ix, token in specs}
            if screen.no_extra_joins(fixed, set()):
                break
        else:
            raise RuntimeError('slope plant cap')
        positive = screen.seed_body(template, rng, fixed)
        panel, start = geometry.starts[2]
        where = start + (lines[2].index('lyn') if unit == 'syllable' else 9)
        mutated = list(positive[panel])
        avoid = set(mutated[where - 1:where + 2])
        allowed = [(candidate + slope * where + offsets[2]) % 83 for candidate in range(83)
                   if candidate not in chart.values()]
        mutated[where] = rng.choice([candidate for candidate in allowed if candidate not in avoid])
        adverse = {**positive, panel: tuple(mutated)}
        outcomes = []
        for body in (positive, adverse):
            expected = phases.decode_fit(precorrect(body, slope), starts, lines, unit, 'raw')
            _, rescanned = records_for(body, lines, unit, True)
            nominated = next((record for b, record in rescanned if b == slope and record['starts'] == starts), None)
            assert (nominated is not None) == (expected[0] == 'pass')
            if nominated is not None:
                assert nominated['phases'] == offsets
            outcomes.append({'nominated': nominated is not None, 'full_arm_hits': len(rescanned)})
        records.append({'unit': unit, 'slope': slope, 'starts': starts, 'outcomes': outcomes})
    return records


def main():
    t0 = time.monotonic()
    bodies, primary_starts = screen.load_csv()
    parts = replay.independent_word_parts()
    identity = tuple(tuple(range(len(row))) for row in parts)
    primary_menu = {geometry.starts for geometry in screen.load_menu(primary_starts)}
    qualifications = controls(bodies, parts, identity, primary_menu)
    eye = catalog(bodies, parts, identity, True)
    physical, _ = replay.physical()
    assert bodies == {name: tuple(cell[-1] for cell in physical[name]) for name in screen.NAMES}
    replay_every_slope(physical, parts, identity, eye)
    earlier = json.loads((screen.OUTPUT / 'phases.json').read_text(encoding='utf-8'))
    for unit in screen.UNITS:
        for b, law in enumerate(screen.LAWS):
            recovered = [record for coefficient, record in eye[unit][1] if coefficient == b]
            assert json.loads(json.dumps(recovered)) == earlier['eye'][f'{unit}/{law}']['records']
    score = total(eye)
    print(json.dumps({'eye_passes': score, 'context_passes': sum(row['context'] == 'pass'
                     for _, rows in eye.values() for _, row in rows)}), flush=True)
    null_source = [total(catalog(bodies, parts, orders))
                   for orders in product(*(permutations(order) for order in identity))]
    rng = random.Random(3364199)
    null_relabel = [total(catalog(free_starts.relabel(bodies, rng), parts, identity)) for _ in range(199)]
    ordered = {unit: 83 * comb(len(free_starts.complete_windows(bodies, width, 'raw')), 3)
               for unit, width in (('syllable', 8), ('letter', 21))}
    report = {'eye': eye, 'eye_count': score, 'charged_triples': ordered, 'plants': qualifications,
              'source_null': null_source, 'structure_null': null_relabel,
              'source_tail': [sum(count >= score for count in null_source), len(null_source)],
              'structure_tail': [1 + sum(count >= score for count in null_relabel), len(null_relabel) + 1],
              'wall_seconds': time.monotonic() - t0}
    (screen.OUTPUT / 'slopes.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('source_tail', 'structure_tail', 'wall_seconds')}))


if __name__ == '__main__':
    main()
