"""Exhaustive affine-parent aliases by coordinate repair and output chart."""

from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import process_time

from model import BULK, FIT, P, RESULTS, CpuCap, cpu_cap, pin, read_json, repair_digest, write_json
from audit335 import chart_masks, explicit_projections
from geometry import affine_reader, possible_report_points, traded_row
from w317_replay import rename
from w335 import charts, iter_bits
from w352_replay import repair_sequences

MENU = charts(P)
PAIRS = tuple(combinations(range(P), 2))
CHART_INDEX = {pair: j for j, pair in enumerate(MENU)}


def reference_mask(word, raw, diagonal):
    pair = next(((old, new) for old, new in zip(word, raw) if old != new), None)
    if pair is None:
        viable = (1 << len(MENU))-1
        for value in set(raw):
            viable &= diagonal[value]
        return viable
    a, b = pair
    if all((b if old == a else a if old == b else old) == new for old, new in zip(word, raw)):
        return 1 << CHART_INDEX[tuple(sorted(pair))]
    return 0


def totals_for_group(packet, truth, diagonal):
    parent = affine_reader(packet['axes'])
    chart = tuple(truth['swap'])
    truth_bit = 1 << CHART_INDEX[chart]
    repair = truth['true_repair']
    fit = tuple(map(tuple, packet['cells']))
    fit_variants = tuple(repair_sequences(fit))
    assert fit_variants[repair] == FIT
    words = [tuple(parent(x, y) for x, y in seq) for seq in fit_variants]
    direct_lookup = [explicit_projections(word, P) for word in words]
    stencil_rows = {x for x, _ in possible_report_points(fit)}
    actual_rows = {x for x, _ in FIT}

    @lru_cache(maxsize=None)
    def compare(observation):
        explicit = tuple(projected.get(observation, 0) for projected in direct_lookup)
        independent = tuple(reference_mask(word, observation, diagonal) for word in words)
        assert explicit == independent
        return explicit

    counts = defaultdict(Counter)
    examples = {}
    pair_words = []
    for pair in PAIRS:
        observation = tuple(rename(chart, parent(traded_row(x, pair), y)) for x, y in FIT)
        masks = compare(observation)
        pair_words.append(masks)
        touched = len(actual_rows.intersection(pair))
        category = f'actual_{touched}' if stencil_rows.intersection(pair) else 'invisible'
        counts[category]['placements'] += 1
        fixed = bool(masks[repair] & truth_bit)
        coordinate_only = any(mask & truth_bit for mask in masks)
        chart_only = bool(masks[repair])
        joint = any(masks)
        assert fixed == (touched == 0)
        counts[category]['both_fixed'] += fixed
        counts[category]['repair_free'] += coordinate_only
        counts[category]['chart_free'] += chart_only
        counts[category]['both_free'] += joint
        if joint:
            if fixed:
                alias_type = 'exact'
            elif coordinate_only and chart_only:
                alias_type = 'either_free'
            elif coordinate_only:
                alias_type = 'repair_only'
            elif chart_only:
                alias_type = 'chart_only'
            else:
                alias_type = 'requires_both'
            counts[category][alias_type] += 1
            if alias_type not in examples:
                examples[alias_type] = {'rows': pair, 'raw': observation,
                                        'first_repair': next(i for i, mask in enumerate(masks) if mask),
                                        'first_chart': next(next(iter_bits(mask)) for mask in masks if mask)}
    return counts, examples, pair_words, compare.cache_info().currsize


def validate_actual(axes, pair, word_masks, prior):
    if 'fit_cubics' not in prior:
        return 'unverified_fit'
    parent = affine_reader(axes)
    intercept = parent(0, 0)
    coefficient = (intercept, (parent(0, 1)-intercept) % P, 0, 0, (parent(1, 0)-intercept) % P, *([0]*11))
    affine_fit = next((groups for form, groups in prior['fit_cubics'] if tuple(form) == coefficient), [])
    replayed = {i: list(iter_bits(mask)) for i, mask in enumerate(word_masks[PAIRS.index(tuple(pair))]) if mask}
    assert dict(affine_fit) == replayed
    return 'affine_survives' if replayed else 'affine_absent'


def main():
    start = process_time()
    commitment = read_json(BULK / 'commitment.json')
    public = {row['id']: row for row in read_json(BULK / 'input.json', commitment['input_sha256'])}
    answers = read_json(BULK / 'answers.json', commitment['answers_sha256'])
    sealed_hash = read_json(BULK / 'sealed_commitment.json')['sha256']
    sealed = read_json(BULK / 'sealed.json', sealed_hash)['records']
    relation = chart_masks(P)
    diagonal = [row[z] for z, row in enumerate(relation)]
    groups = {}
    try:
        with cpu_cap(150-(process_time()-start)):
            for name, answer in answers.items():
                if answer['kind'] != 'affine':
                    continue
                packet = public[name]
                counts, examples, masks, unique_words = totals_for_group(packet, answer, diagonal)
                planted = {detail['kind']: validate_actual(packet['axes'], detail['row_pair'], masks, sealed[key])
                           for key, detail in answers.items()
                           if detail['group'] == answer['group'] and detail['row_pair']}
                digest = repair_digest(masks)
                groups[answer['group']] = {'affine_ticket': name, 'counts': counts, 'examples': examples,
                                           'collected_word_count': unique_words, 'menu_digest': digest,
                                           'planted_checks': planted}
    except CpuCap:
        capped = True
    else:
        capped = False
    group_hash = sha256(''.join(row['menu_digest'] for row in groups.values()).encode()).hexdigest()
    receipt = {'groups': groups, 'capped': capped, 'axes_completed': len(groups), 'menu_sha256': group_hash,
               'cpu_seconds': process_time()-start, 'script': pin(Path(__file__).resolve())}
    print('Alias census', write_json(RESULTS / 'aliases.json', receipt), receipt['cpu_seconds'])


if __name__ == '__main__':
    main()
