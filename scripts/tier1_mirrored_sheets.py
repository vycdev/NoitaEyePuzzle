"""A82 Tier1: one fixed staggered-coordinate E/W reflection and gaze swap.

python scripts/tier1_mirrored_sheets.py --nulls 199 --seed 202610100082
Primary statistic is minimum exact glyph-agreement rate across four body pairs.
"""
import argparse
import ast
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import time

WORK = Path(__file__).resolve().parents[1]
ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = WORK / 'results/tier1_mirrored_sheets_20261010'
ROOT_INPUTS = ('AGENTS.md', 'notes/IDEAS.md', 'data/research-map.json',
               'scripts/tier1_music.py', 'results/tier1_overlays_20261010/RESULT.json',
               'data/derived/messages.json')
PAIRS = tuple((f'east{i}', f'west{i}') for i in range(1, 5))
GAZE = (0, 1, 4, 3, 2)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    normalized = data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
    return {'path': str(path.resolve()), 'bytes': len(data), 'sha256': sha(data),
            'normalized_utf8_lf_sha256': sha(normalized)}


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def guarded_streams():
    path = ROOT / 'scripts/tier1_music.py'
    source = path.read_text('utf-8-sig')
    selected = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == 'streams']
    assert len(selected) == 1 and not selected[0].decorator_list
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for n in ast.walk(selected[0]))
    namespace = {}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)
    segment = ast.get_source_segment(source, selected[0]).replace('\r\n', '\n').replace('\r', '\n')
    return namespace['streams'], {'path': str(path.resolve()), 'function': 'streams',
                                 'normalized_function_source_sha256': sha(segment.encode('utf-8')),
                                 'scope': 'Only this pure FunctionDef, used in synthetic fixture; no module imports/main executed.'}


def digits(label):
    return (label // 25, label // 5 % 5, label % 5)


def centre_mask(label):
    return tuple(d == 0 for d in digits(label))


def centre_classes():
    classes = {}
    for label in range(83):
        classes.setdefault(centre_mask(label), []).append(label)
    assert sorted(v for values in classes.values() for v in values) == list(range(83))
    return classes


def class_permutation(rng, classes):
    permutation = list(range(83))
    for labels in classes.values():
        shuffled = labels[:]
        rng.shuffle(shuffled)
        for original, target in zip(labels, shuffled):
            permutation[original] = target
    assert sorted(permutation) == list(range(83))
    assert all(centre_mask(label) == centre_mask(target) for label, target in enumerate(permutation))
    return permutation


def reflect(xy, axis_sum):
    x2, row = xy
    return (axis_sum - x2, row)


def coordinate_plan(east_lengths, west_lengths, east_blocked, west_blocked, axis_sum):
    east = {(2 * c + r % 2, r): (r, c) for r, length in enumerate(east_lengths) for c in range(length)
            if (r, c) not in east_blocked}
    west = {reflect((2 * c + r % 2, r), axis_sum): (r, c)
            for r, length in enumerate(west_lengths) for c in range(length) if (r, c) not in west_blocked}
    common = sorted(east.keys() & west.keys(), key=lambda xy: (xy[1], xy[0]))
    contacts = tuple((east[xy], west[xy]) for xy in common)
    assert len(set(a for a, _ in contacts)) == len(contacts)
    assert len(set(b for _, b in contacts)) == len(contacts)
    description = {'east_known_body_cells': len(east), 'west_known_body_cells': len(west),
                   'common_known_cells': len(common), 'east_unmatched_known_cells': len(east) - len(common),
                   'west_unmatched_known_cells': len(west) - len(common),
                   'common_coordinate_sha256': sha(json.dumps(common, separators=(',', ':')).encode('utf-8'))}
    return contacts, description


def geometry_plans(messages):
    """Geometry/ownership only; never inspect any actual label/digit here."""
    axes, blocked = {}, {}
    for name, message in messages.items():
        lengths = tuple(map(len, message['rows']))
        seen = set()
        suppressed = set()
        for ordinal, trigram in enumerate(message['trigrams']):
            assert len(trigram['coordinates']) == 3
            for r, c in trigram['coordinates']:
                assert 0 <= r < len(lengths) and 0 <= c < lengths[r] and (r, c) not in seen
                seen.add((r, c))
                if ordinal < 16:
                    suppressed.add((r, c))
        assert len(seen) == sum(lengths)
        if not lengths or not lengths[0]:
            axes[name] = {'first_row_length': lengths[0] if lengths else 0, 'axis_sum': None}
        else:
            extent_min, extent_max = 0, 2 * (lengths[0] - 1)
            axes[name] = {'first_row_length': lengths[0], 'first_row_x2_extents': [extent_min, extent_max],
                          'axis_sum': extent_min + extent_max,
                          'matches_requested39_cell_0_to76_extents': lengths[0] == 39 and [extent_min, extent_max] == [0, 76],
                          'formula': 'Reflect about midpoint of the first physical row: x2_new=min_x2+max_x2-x2. No fitted offset.'}
        axes[name]['physical_row_lengths'] = list(lengths)
        axes[name]['masked_first16_cells'] = len(suppressed)
        blocked[name] = suppressed
    plans, descriptions = {}, {}
    for east, west in PAIRS:
        assert east in messages and west in messages
        axis = axes[west]['axis_sum']
        if axis is None:
            plans[(east, west)] = ()
            descriptions[east + '/' + west] = {'common_known_cells': 0, 'empty_axis': True}
            continue
        plan, description = coordinate_plan(tuple(map(len, messages[east]['rows'])), tuple(map(len, messages[west]['rows'])),
                                            blocked[east], blocked[west], axis)
        plans[(east, west)] = plan
        descriptions[east + '/' + west] = {**description, 'west_axis_sum': axis,
                                           'east_first_row_axis_sum': axes[east]['axis_sum']}
    return plans, axes, descriptions


def reconstruct(messages, permutation):
    assert sorted(permutation) == list(range(83))
    result = {}
    for name, message in messages.items():
        rows = [row[:] for row in message['rows']]
        values = [permutation[v] for v in message['values']]
        for trigram, label in zip(message['trigrams'], values):
            for (r, c), digit in zip(trigram['coordinates'], digits(label)):
                rows[r][c] = digit
        result[name] = {**message, 'rows': rows, 'values': values}
    return result


def pair_agreement(east_rows, west_rows, contacts, baseline=False):
    numerator = sum(east_rows[er][ec] == GAZE[west_rows[wr][wc]] for (er, ec), (wr, wc) in contacts)
    denominator = len(contacts)
    rate = Fraction(numerator, denominator) if denominator else None
    result = {'numerator': numerator, 'denominator': denominator, 'agreement_rate': float(rate) if rate is not None else None}
    if baseline:
        ecounts, wcounts, confusion = [0] * 5, [0] * 5, [[0] * 5 for _ in range(5)]
        for (er, ec), (wr, wc) in contacts:
            a, b = east_rows[er][ec], GAZE[west_rows[wr][wc]]
            ecounts[a] += 1; wcounts[b] += 1; confusion[a][b] += 1
        result.update(east_glyph_counts=ecounts, west_reflected_gaze_counts=wcounts, confusion_matrix=confusion,
                      east_glyph_proportions=[c / denominator for c in ecounts] if denominator else [None] * 5,
                      west_reflected_gaze_proportions=[c / denominator for c in wcounts] if denominator else [None] * 5,
                      independent_marginal_agreement_baseline=sum(a * b for a, b in zip(ecounts, wcounts)) / denominator ** 2 if denominator else None,
                      centre_agreements=confusion[0][0], arrow_agreements=sum(confusion[d][d] for d in range(1, 5)),
                      baseline_scope='Descriptive only; neither marginal-baseline gain nor centre/arrow subsets are selection/significance metrics.')
    return rate, result


def evaluate(messages, plans, baseline=False):
    rates, detail = [], {}
    for (east, west), contacts in plans.items():
        rate, pair = pair_agreement(messages[east]['rows'], messages[west]['rows'], contacts, baseline)
        rates.append(rate)
        detail[east + '/' + west] = pair
    if any(rate is None for rate in rates):
        return None, {'minimum_pair_agreement': None, 'pairs': detail, 'empty_domain': True}
    statistic = min(rates)
    return statistic, {'minimum_pair_agreement': float(statistic),
                       'exact_fraction': [statistic.numerator, statistic.denominator], 'pairs': detail, 'empty_domain': False}


def verify_values(packet):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    assert len(packet['messages']) == 9
    for message in packet['messages'].values():
        for ordinal, trigram in enumerate(message['trigrams']):
            value = trigram['value']
            assert 0 <= value < 83 and message['values'][ordinal] == value and trigram['index'] == ordinal
            assert tuple(trigram['digits']) == digits(value)
            assert tuple(message['rows'][r][c] for r, c in trigram['coordinates']) == digits(value)
        assert not any(a == b for a, b in zip(message['values'], message['values'][1:]))


def implementation_checks(streams):
    east = [[0, 1, 2, 3], [4, 0, 1, 2]]
    west = [[3, 4, 1, 0], [1, 0, 2, 3]]
    contacts, description = coordinate_plan((4, 4), (4, 4), set(), set(), 6)
    rate, pair = pair_agreement(east, west, contacts, True)
    assert rate == 1 and pair['numerator'] == pair['denominator'] == 7
    assert description['east_unmatched_known_cells'] == description['west_unmatched_known_cells'] == 1
    assert pair['centre_agreements'] == 2
    assert ((1, 3), (1, 3)) not in contacts
    for x2, row in ((-1, 1), (0, 0), (7, 1), (76, 0), (77, 1)):
        assert reflect(reflect((x2, row), 6), 6) == (x2, row)
    assert all(GAZE[GAZE[d]] == d for d in range(5)) and GAZE[0] == 0
    masked, _ = coordinate_plan((4, 4), (4, 4), {(0, 0), (1, 0)}, {(0, 3), (1, 2), (0, 0)}, 6)
    assert len(masked) == 4
    assert all(a not in {(0, 0), (1, 0), (0, 3)} for a, _ in masked)
    assert pair_agreement(east, west, masked)[0] == 1
    empty, _ = coordinate_plan((1,), (1,), {(0, 0)}, {(0, 0)}, 0)
    assert empty == () and pair_agreement([[0]], [[0]], empty)[0] is None
    empty_stat, _ = evaluate({'e': {'rows': [[0]]}, 'w': {'rows': [[0]]}}, {('e', 'w'): empty})
    assert empty_stat is None
    # Nine synthetic packets only; all permutations are common to all messages.
    messages = {}
    for ordinal in range(9):
        values = list(range(16)) + [16 + (3 * ordinal + j) % 10 for j in range(4)]
        flat = [d for value in values for d in digits(value)]
        rows, start = [], 0
        for length in (9, 21, 30):
            rows.append(flat[start:start + length]); start += length
        coords = [(r, c) for r, row in enumerate(rows) for c in range(len(row))]
        trigrams = [{'value': v, 'coordinates': coords[3 * j:3 * j + 3]} for j, v in enumerate(values)]
        messages[f'synthetic{ordinal}'] = {'rows': rows, 'values': values, 'trigrams': trigrams}
    classes, rng_a, rng_b = centre_classes(), random.Random(8201), random.Random(8202)
    cases = 0
    for _ in range(10):
        ordinary = list(range(83)); rng_a.shuffle(ordinary)
        masked = class_permutation(rng_b, classes)
        for kind, permutation in (('ordinary', ordinary), ('centre_mask', masked)):
            rebuilt = reconstruct(messages, permutation)
            assert len(rebuilt) == 9
            assert len({tuple(m['values'][:16]) for m in rebuilt.values()}) == 1
            for name, message in messages.items():
                target = rebuilt[name]
                assert list(map(len, target['rows'])) == list(map(len, message['rows']))
                assert not any(a == b for a, b in zip(target['values'], target['values'][1:]))
                original, relabeled = message['values'], target['values']
                assert all((original[i] == original[j]) == (relabeled[i] == relabeled[j]) for i in range(20) for j in range(20))
                if kind == 'centre_mask':
                    assert [[d == 0 for d in row] for row in target['rows']] == [[d == 0 for d in row] for row in message['rows']]
                helper = streams({name: message}, permutation)
                assert helper['canonical_digits'][0] == ''.join(str(d) for value in relabeled[16:] for d in digits(value))
                assert sum(map(len, helper['physical_rows'])) == 12
            cases += 1
    return {'synthetic_mirrored_staggered_grid': {'agreement': '7/7', 'unmatched_odd_row_cells_per_sheet': 1, 'retained_centre_matches': 2},
            'header_mask_before_reflection_fixture': '4/4, reflected mask and asymmetric masked hole excluded',
            'coordinate_and_all5_gaze_involutions': True, 'no_padding_wrapping_absent_cell_tie': True,
            'empty_domain_is_UNKNOWN_not_zero_agreement': True,
            'common_permutation_and_centre_class_invariant_fixtures_all9_synthetic_messages': cases,
            'class_partition_sizes': {''.join('1' if b else '0' for b in key): len(v) for key, v in classes.items()},
            'performed_before_actual_Eye_values': True}


def stream_seed(base_seed, tag):
    return int.from_bytes(hashlib.sha256(f'{base_seed}:{tag}'.encode('utf-8')).digest()[:8], 'big')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=202610100082)
    args = parser.parse_args()
    assert args.nulls == 199
    assert not any((OUT / name).exists() for name in ('INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    started = time.monotonic()
    streams, helper_receipt = guarded_streams()
    checks = implementation_checks(streams)
    packet_path = ROOT / 'data/derived/messages.json'
    packet = json.loads(packet_path.read_text('utf-8-sig'))
    plans, axes, descriptions = geometry_plans(packet['messages'])
    print(json.dumps({'geometry_first_rows': len(axes), 'source_axis_sums': sorted({a['axis_sum'] for a in axes.values() if a['axis_sum'] is not None}),
                      'common_pair_domains': {p: d['common_known_cells'] for p, d in descriptions.items()}, 'synthetic_invariant_cases': 20}), flush=True)
    inputs = {name: receipt(ROOT / name) for name in ROOT_INPUTS}
    tags = ('A_common83', 'B_centre_mask')
    seeds = {tag: stream_seed(args.seed, tag) for tag in tags}
    classes = centre_classes()
    menu = {
        'pairs': [list(pair) for pair in PAIRS], 'body_header_trigrams_removed': 16,
        'coordinates': 'Native row r, column c, x2=2*c+(r%2), y=r.',
        'axis': 'West x2 -> first_row_min_x2+first_row_max_x2-x2. Geometry verified before actual glyph-value checking/evaluation; actual39-cell first-row extents0..76 imply76-x2.',
        'gaze_map_0_1_2_3_4': list(GAZE),
        'mask_intersection': 'Suppress true first16 canonical trigram glyph coordinates separately on each sheet; reflect west known-coordinate set, compare only exact known intersections. No absent-cell padding/wrapping/ties or offset/alignment/D4 search.',
        'primary': 'Minimum of four exact equal-glyph agreement rates after west gaze reflection. Centre=0 remains a real matching class and is never discarded. All four domains must be nonempty.',
        'exact_arithmetic': 'Rates and minimum compared as integer Fractions; null statistic>=actual is an exceedance, with exact conservative ties.',
        'baselines': 'Per-pair glyph counts/proportions, independent-marginal expected agreement, centre/arrow match counts and null per-pair means are descriptive only; no additional metric selection.',
        'null_A': '199 uniform permutations of all83 labels.',
        'null_B': '199 permutations only within orthodox three-digit centre-mask classes; preserve every physical centre coordinate.',
        'shared': 'Each entire permutation is shared across all nine messages, with relabeled trigrams reconstructed at original physical ownership before the same fixed paired test.',
        'decision': 'Add-one p for each ensemble; primary p=max(p_A,p_B). SIGNAL iff all domains nonempty and primary p<=.01; otherwise NOTHING. Empty domain is UNCLEAR, zero null execution.',
        'post_evaluation_extensions': 'None; A83/A84 remain queued and are not implemented/tested here.',
    }
    record = {
        'tier': 1, 'idea': 'A82', 'owned_paths': [str(Path(__file__).resolve()), str(OUT / 'INPUTS.json'), str(OUT / 'RESULT.json'), str(OUT / 'generated')],
        'exact_input_allowlist': inputs, 'guarded_helper': helper_receipt,
        'duplicate_scope': {'A28_exact_receipt': 'results/tier1_overlays_20261010/RESULT.json, parent explicitly corrected plural path before access.',
                            'distinction': 'A28 compares original start-aligned difference/equality/XOR raster connectedness and edge metrics. A82 tests one fixed geometric reflection plus literal gaze reflection, exact match rates and all-four-pair minimum.',
                            'map_ledger': 'Exact named files checked before implementation; no same mirrored-gaze/minimum-pair hypothesis found.'},
        'menu': menu, 'geometry_before_values': axes, 'fixed_pair_domains': descriptions,
        'null': {'count_each': args.nulls, 'base_seed': args.seed, 'stream_seeds': seeds,
                 'seed_derivation': 'First8 bytes of SHA256(UTF8(f"{base_seed}:{tag}")), big-endian integer; independent tags A_common83 and B_centre_mask.',
                 'centre_class_labels': {''.join('1' if b else '0' for b in key): values for key, values in classes.items()},
                 'invariants': ['bijective0..82 labels and equality/no adjacent repeated labels', 'shared headers under the same full permutation',
                                'all9 physical grids, lengths, trigram ownership and same H16 known-coordinate domains',
                                'B preserves each three-digit centre mask and thus every physical centre cell'],
                 'A_does_not_preserve': 'Original centre/orientation margins.', 'B_does_not_preserve': 'Original noncentre arrow-direction margins.'},
        'implementation_fixtures': checks,
        'limits': ['All-nine already exposed data, no hidden holdout, recovery, independent prediction/review or image-family exclusion.',
                   'E/W names select the fixed pairs; the mirror relation is an experimental hypothesis, not a verified authored Noita instruction.',
                   'Only exact coordinate intersections count; unmatched ragged/odd-row/header cells remain unavailable, not inferred equal or zero.',
                   'Primary=min pair rate and conservative larger null p were specified before values; reported baseline gains are not alternative tests.',
                   'E5 is reconstructed under common control permutations but is unpaired and contributes no statistic.',
                   'A83 panel seams and A84 raw-row parity remain queued; no access to their new sources/scripts or tests.'],
        'source_script': receipt(Path(__file__)), 'generated_manifest': [],
        'dependencies': 'Python standard library; exact guarded music.streams only for synthetic reconstruction fixture.',
        'regenerate': f'python scripts/tier1_mirrored_sheets.py --nulls {args.nulls} --seed {args.seed}',
    }
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'INPUTS.json', record)
    verify_values(packet)
    messages = packet['messages']
    assert reconstruct(messages, list(range(83))) == messages
    statistic, actual = evaluate(messages, plans, baseline=True)
    ensembles = {}
    if statistic is not None:
        for tag in tags:
            rng, trials = random.Random(seeds[tag]), []
            for trial in range(args.nulls):
                if tag == 'A_common83':
                    permutation = list(range(83)); rng.shuffle(permutation)
                else:
                    permutation = class_permutation(rng, classes)
                control = reconstruct(messages, permutation)
                if tag == 'B_centre_mask':
                    assert all((a == 0) == (b == 0) for name in messages
                               for old, new in zip(messages[name]['rows'], control[name]['rows']) for a, b in zip(old, new))
                null_statistic, detail = evaluate(control, plans)
                assert null_statistic is not None
                for pair, domain in actual['pairs'].items():
                    assert detail['pairs'][pair]['denominator'] == domain['denominator']
                detail['exceeds_actual_exact'] = null_statistic >= statistic
                trials.append(detail)
            exceed = sum(t['exceeds_actual_exact'] for t in trials)
            values = [t['minimum_pair_agreement'] for t in trials]
            ensembles[tag] = {'seed': seeds[tag], 'trials': args.nulls, 'exceedances': exceed,
                              'p_add_one': (exceed + 1) / (args.nulls + 1),
                              'minimum_statistic_null_mean': sum(values) / len(values), 'null_min': min(values), 'null_max': max(values),
                              'pairwise_null_agreement_means': {pair: sum(t['pairs'][pair]['agreement_rate'] for t in trials) / len(trials) for pair in actual['pairs']},
                              'null_statistics': trials}
            print(json.dumps({'ensemble': tag, 'exceedances': exceed, 'nulls': args.nulls, 'p_add_one': ensembles[tag]['p_add_one']}), flush=True)
    primary_p = max(e['p_add_one'] for e in ensembles.values()) if ensembles else None
    result = {
        'tier': 1, 'idea': 'A82', 'result': 'UNCLEAR' if primary_p is None else 'SIGNAL' if primary_p <= .01 else 'NOTHING',
        'minimum_pair_agreement': actual['minimum_pair_agreement'], 'primary_p_add_one': primary_p,
        'actual': actual, 'null_ensembles': ensembles, 'nulls_each': args.nulls if ensembles else 0,
        'base_seed': args.seed, 'menu': menu, 'geometry_before_values': axes, 'fixed_pair_domains': descriptions,
        'coverage': {'all_messages_reconstructed': len(messages), 'paired_messages': 8, 'unpaired_messages': ['east5'],
                     'common_known_body_cells_total': sum(len(plan) for plan in plans.values())},
        'duplicate_scope': record['duplicate_scope'], 'null_definition': record['null'], 'implementation_fixtures': checks,
        'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()), 'source_script': record['source_script'],
        'limits': record['limits'], 'generated_manifest': [], 'dependencies': record['dependencies'],
        'regenerate': record['regenerate'], 'elapsed_seconds': time.monotonic() - started,
    }
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({key: result[key] for key in ('idea', 'result', 'minimum_pair_agreement', 'primary_p_add_one', 'elapsed_seconds')}), flush=True)


if __name__ == '__main__':
    main()
