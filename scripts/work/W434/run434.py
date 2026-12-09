"""Qualify, decide and audit both W434 reflected-reset arms."""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from random import Random
from time import monotonic, process_time

from reflected434 import ROOT, BudgetReached, Reflected, checkpoint, erase, independent_inventory, reconstruct
from replay434 import LiteralTrace, check_witness, physical


PRIME, SEED = 83, 20261209434
RESET_MASKS = (1, 2, 4, 8, 85, 170, 254, 255)
RESULTS = ROOT / 'results/work/W434'
W398 = ROOT / 'results/work/W398/target_audit.json'
W414 = ROOT / 'results/work/W414/short_inventory.json'


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(name, value):
    data = json.dumps(value, separators=(',', ':'), sort_keys=True, allow_nan=False) + '\n'
    assert len(data.encode()) < 2 ** 20
    (RESULTS / f'{name}.json').write_text(data)


def registered(shape):
    receipt = load(W398)
    assert all(digest(ROOT / path) == pin for path, pin in receipt['input_sha256'].items())
    columns = receipt['alternatives']['columns']
    keys = shape[1]
    assert len(keys) == 258 and len(columns) == len(set(columns)) == receipt['upper'] == 24
    earlier = {keys[c][0] for c in columns}
    later = {keys[c][1] for c in columns}
    assert len(earlier) == 21 and len(later) == 24 and not earlier & later
    union = earlier | later
    assert len(union) == 45
    explanations = load(W414)['explanations']
    assert len(explanations) == 3
    return {'unmasked': set(), 'union': union}, explanations


def audit_faces(words, rows, prime, shape, explanations, result, deadline, all_short=False):
    basis = result['basis_ties']
    trace = LiteralTrace(words, rows, prime, basis, shape)
    signature_count = 1 << len(basis)
    reset_count = 1 << (len(words) - 1)
    full_count = signature_count * reset_count
    assert len(result['faces']) <= full_count
    counts = Counter()
    alternatives = Counter()
    resets = defaultdict(Counter)
    checked = set()
    loaded_witnesses = {int(k): witness for k, witness in result['witnesses'].items()}
    seen_witnesses = set()

    def check_short(reason, signature, reset, orientations, key):
        explanation = explanations[reason['index']]
        if reason['kind'] == 'registered_sum':
            polarity = explanation['proofs'][reason['branch']]['polarity']
            if not all(orientations[r] == s for r, s in polarity):
                return False
            relevant = {cell[0] for r, c, _ in explanation['proofs'][reason['branch']]['terms']
                        for cell in trace.columns[r][c]}
        else:
            if orientations[explanation['runs'][-1]] != -1:
                return False
            relevant = set()
            signature = 0
        reverse = {i + 1 for i in trace.selected(reset)}
        cache_key = key, signature, frozenset(reverse & relevant)
        if cache_key not in checked:
            counts['literal_registered_terms'] += trace.check_registered(
                reason, explanations, orientations, trace.action_signs(signature), reverse)
            checked.add(cache_key)
        return True

    for joint, code in enumerate(result['faces']):
        checkpoint(deadline)
        reset, signature = divmod(joint, signature_count)
        if code == -2:
            witness = loaded_witnesses[joint]
            assert (witness['reset'], witness['signature']) == (reset, signature)
            physical_result = check_witness(trace, words, rows, prime, witness)
            counts.update(physical_result)
            resets[reset]['sat'] += 1
            seen_witnesses.add(joint)
            continue
        if code == -1:
            resets[reset]['unknown'] += 1
            continue
        assert 0 <= code < len(result['reasons'])
        reason = result['reasons'][code]
        kind = reason['kind']
        orientations = trace.runs_at(signature, reset)
        if kind.startswith('registered'):
            assert check_short(reason, signature, reset, orientations, code)
        elif kind == 'run':
            r = reason['run']
            key = code, orientations[r]
            if key not in checked:
                trace.check_run(r, orientations[r], reason['failure'], reason['columns'])
                checked.add(key)
        else:
            all_ratios = trace.ties_at(signature, reset)
            relevant = tuple(all_ratios[i] for i, _ in reason['terms']) if kind == 'collision' else tuple(all_ratios)
            key = code, relevant
            if key not in checked:
                totals = trace.check_field(reason, signature, reset, deadline)
                if totals is None:
                    resets[reset]['unknown'] += 1
                    continue
                counts.update(totals)
                checked.add(key)
        resets[reset]['unsat'] += 1
        counts[kind] += 1
        if all_short:
            for idx, explanation in enumerate(explanations):
                options = [{'kind': 'registered_reflection', 'index': idx}]
                options.extend({'kind': 'registered_sum', 'index': idx, 'branch': j}
                               for j in range(len(explanation['proofs'])))
                matching = [reason for reason in options if check_short(
                    reason, signature, reset, orientations, ('alternative', idx, reason.get('branch', -1)))]
                assert len(matching) <= 1
                if matching:
                    alternatives[idx, matching[0]['kind'], matching[0].get('branch', -1)] += 1

    assert seen_witnesses == set(loaded_witnesses)
    for reset in range(reset_count):
        resets[reset]['unknown'] += signature_count - sum(resets[reset].values())
    totals = Counter()
    for row in resets.values():
        totals.update(row)
    assert sum(totals.values()) == full_count
    status = 'SAT' if totals['sat'] else 'UNKNOWN' if totals['unknown'] else 'UNSAT'
    return {'status': status, 'rank': len(basis), 'signatures_per_reset': signature_count,
            'reset_patterns': reset_count, **totals, 'checks': dict(counts),
            'all_short': [[*key, n] for key, n in sorted(alternatives.items())],
            'unknown_resets': [r for r in range(reset_count) if resets[r]['unknown']],
            'fully_excluded_resets': sum(resets[r]['unsat'] == signature_count for r in range(reset_count))}


def canonical(rows, erased):
    seen = {}
    return tuple(tuple(None if (p, t) in erased else seen.setdefault(glyph, len(seen))
                       for t, glyph in enumerate(row, 1)) for p, row in enumerate(rows))


def partitions(size, prime, fixed=()):
    if len(fixed) == size:
        yield fixed
    else:
        for glyph in range(min(max(fixed, default=-1) + 2, prime)):
            yield from partitions(size, prime, (*fixed, glyph))


def gather_rows(words, decks, moves, prime):
    inverse = {a: tuple((s * (new - b)) % prime for new in range(prime))
               for a, (s, b) in moves.items()}
    result = []
    for word, deck in zip(words, decks):
        reads = []
        for action in word:
            deck = tuple(deck[i] for i in inverse[action])
            reads.append(deck[0])
        result.append(tuple(reads))
    return tuple(result)


def fail_if_accepted(callback):
    try:
        callback()
    except (AssertionError, KeyError, ValueError):
        return
    raise AssertionError('corruption accepted')


def tiny(prime):
    began, wall = process_time(), monotonic()
    deadline = began + 360
    replay_cpu = 0.0
    words = [tuple(w) for k in (1, 2, 3) for w in product(range(2), repeat=k)]
    moves = list(product((1, -1), range(prime)))
    deck = tuple(range(prime))
    mirror = tuple(-i % prime for i in range(prime))
    oracle = []
    for a, b in product(moves, repeat=2):
        selected = {0: a, 1: b}
        ordinary = [gather_rows((w,), (deck,), selected, prime)[0] for w in words]
        reflected = [gather_rows((w,), (mirror,), selected, prime)[0] for w in words]
        oracle.append(({action for action, (s, _) in selected.items() if s < 0}, ordinary, reflected))
    counts = defaultdict(Counter)
    corrupt = set()
    for i, j in product(range(len(words)), repeat=2):
        checkpoint(deadline)
        pair = (words[i], words[j])
        lengths = len(pair[0]), len(pair[1])
        combined = sum(lengths)
        fake = (tuple(0 for _ in pair[0]), tuple(0 for _ in pair[1]))
        arrangement = Reflected(pair, fake, prime)
        trace = LiteralTrace(pair, fake, prime, arrangement.basis)
        oriented = [(trace.signature(negatives), ordinary[i], ordinary[j], reflected[j])
                    for negatives, ordinary, reflected in oracle]
        assert counts['geometry']['word_pairs'] < 196
        counts['geometry']['word_pairs'] += 1
        for omitted in range(-1, combined):
            phases = 'unmasked' if omitted < 0 else 'one_erased'
            erased = set()
            if 0 <= omitted < lengths[0]:
                erased = {(0, omitted + 1)}
            elif omitted >= lengths[0]:
                erased = {(1, omitted - lengths[0] + 1)}
            expected = defaultdict(set)
            for sig, a, b, mirror_b in oriented:
                expected[canonical((a, b), erased)].add(sig)
                expected[canonical((a, mirror_b), erased)].add(arrangement.signatures + sig)
            remaining = combined - bool(erased)
            for values in partitions(remaining, prime):
                expanded = list(values)
                if erased:
                    expanded.insert(omitted, None)
                rows = (tuple(expanded[:lengths[0]]), tuple(expanded[lengths[0]:]))
                model = Reflected(pair, rows, prime)
                result = model.solve(deadline, stop_at_witness=False)
                actual = set(result['witnesses'])
                assert len(result['faces']) == 2 * arrangement.signatures and -1 not in result['faces']
                assert actual == expected[rows], (prime, pair, rows, sorted(actual), sorted(expected[rows]))
                counts[phases].update(patterns=1, joint_faces=len(result['faces']), compatible_faces=len(actual),
                                      excluded_faces=len(result['faces']) - len(actual), compatible_patterns=bool(actual))
                replay_started = process_time()
                audit = audit_faces(pair, rows, prime, None, (), result, min(deadline, replay_started + 1))
                assert audit.get('sat', 0) == len(actual) and not audit.get('unknown')
                counts[phases].update(audit['checks'])
                if 'chart' not in corrupt and actual:
                    bad = deepcopy(result['witnesses'][min(actual)])
                    bad['coordinates'][0] = bad['coordinates'][1]
                    fail_if_accepted(lambda: check_witness(trace, pair, rows, prime, bad))
                    corrupt.add('chart')
                if 'coverage' not in corrupt and result['reasons']:
                    bad = {**result, 'faces': result['faces'][:-1],
                           'witnesses': {k: v for k, v in result['witnesses'].items()
                                         if k < len(result['faces']) - 1}}
                    trimmed = audit_faces(pair, rows, prime, None, (), bad, deadline)
                    assert trimmed['unknown'] == 1
                    corrupt.add('coverage')
                if 'coefficient' not in corrupt:
                    choices = [k for k, reason in enumerate(result['reasons']) if reason['kind'] == 'collision']
                    if choices:
                        reason = result['reasons'][choices[0]]
                        tie, coeff = reason['terms'][0]
                        bad = deepcopy(result)
                        bad['reasons'][choices[0]]['terms'][0] = (tie, (coeff + 1) % prime)
                        fail_if_accepted(lambda: audit_faces(pair, rows, prime, None, (), bad, deadline))
                        corrupt.add('coefficient')
                replay_cpu += process_time() - replay_started
    assert 'chart' in corrupt and (prime == 3 or {'coefficient', 'coverage'} <= corrupt)
    total = process_time() - began
    save(f'tiny{prime}', {'prime': prime, 'results': counts, 'invalid_cases_checked': sorted(corrupt),
                          'oracle_action_pairs': len(oracle), 'cpu_seconds': total,
                          'search_cpu_seconds': total - replay_cpu, 'replay_cpu_seconds': replay_cpu,
                          'wall_seconds': monotonic() - wall})
    print(prime, {k: (v['patterns'], v['joint_faces'], v['excluded_faces'])
                  for k, v in counts.items() if k != 'geometry'}, round(total, 3), flush=True)


def control_packet(words, reset, rng):
    deck = tuple(rng.sample(range(PRIME), PRIME))
    flipped = tuple(deck[-i % PRIME] for i in range(PRIME))
    reflected = tuple(flipped if p and reset & (1 << (p - 1)) else deck for p in range(len(words)))
    arbitrary = tuple((deck[0], *rng.sample(deck[1:], PRIME - 1)) for _ in words)
    actions = tuple(dict.fromkeys(action for word in words for action in word))
    moves = {a: (rng.choice((1, -1)), rng.randrange(PRIME)) for a in actions}
    return reflected, arbitrary, moves


def controls():
    began, wall = process_time(), monotonic()
    primary, shape = reconstruct()
    words = primary.words
    masks, explanations = registered(shape)
    rng = Random(SEED)
    details, totals = [], defaultdict(Counter)
    replay_cpu = 0.0
    for reset in RESET_MASKS:
        for draw in range(1, 65):
            reflected, arbitrary, moves = control_packet(words, reset, rng)
            legal = gather_rows(words, reflected, moves, PRIME)
            null = gather_rows(words, arbitrary, moves, PRIME)
            if all(len({g for row in erase(packet, masks['union']) for g in row if g is not None})
                   == PRIME for packet in (legal, null)):
                break
        else:
            raise RuntimeError(f'no admissible pair at {reset}')
        replay_started = process_time()
        assert physical(words, reflected, moves, PRIME)[0] == legal
        assert physical(words, arbitrary, moves, PRIME)[0] == null
        replay_cpu += process_time() - replay_started
        entry = {'reset': reset, 'draw': draw, 'arms': {}}
        for arm, mask in masks.items():
            entry['arms'][arm] = {}
            for label, packet in (('reflected', legal), ('arbitrary', null)):
                rows = erase(packet, mask)
                model = Reflected(words, rows, PRIME, shape, explanations)
                start = process_time()
                result = model.solve(min(began + 1_500, start + 75))
                search = process_time() - start
                replay_started = process_time()
                if label == 'reflected':
                    trace = LiteralTrace(words, rows, PRIME, result['basis_ties'], shape)
                    planted = {'moves': moves, 'reset': reset,
                               'coordinates': {g: i for i, g in enumerate(reflected[0])},
                               'predictions': [[p, t, legal[p][t - 1]] for p, t in sorted(mask)]}
                    supplied = check_witness(trace, words, rows, PRIME, planted, check_face=False)
                    totals[arm]['supplied_reflected'] += 1
                    totals[arm].update({f'supplied_{k}': v for k, v in supplied.items()})
                    assert model.rank == 6 and model.resets == 256
                audit = audit_faces(words, rows, PRIME, shape, explanations, result, replay_started + 8)
                replay_cpu += process_time() - replay_started
                assert label != 'reflected' or audit['status'] != 'UNSAT'
                totals[arm][f'{label}_{audit["status"]}'] += 1
                entry['arms'][arm][label] = {'audit': audit, 'search_cpu_seconds': search,
                                             'field_calls': result['field_calls'],
                                             'finite_nodes': result['finite_nodes']}
        details.append(entry)
        print('control reset', reset, 'cumulative CPU', round(process_time() - began, 3), flush=True)
    assert all(totals[arm]['supplied_reflected'] == 8 for arm in masks)
    total = process_time() - began
    save('controls', {'seed': SEED, 'mask_menu': sorted(masks), 'details': details, 'totals': totals,
                      'search_cpu_seconds': total - replay_cpu, 'replay_cpu_seconds': replay_cpu,
                      'wall_seconds': monotonic() - wall})
    print(dict(totals), flush=True)


def target():
    began, wall = process_time(), monotonic()
    for n in (3, 5):
        assert load(RESULTS / f'tiny{n}.json')['results']['geometry']['word_pairs'] == 196
    assert all(record['supplied_reflected'] == 8 for record in
               load(RESULTS / 'controls.json')['totals'].values())
    primary, shape = reconstruct()
    masks, explanations = registered(shape)
    for arm, mask in masks.items():
        model = Reflected(primary.words, erase(primary.rows, mask), PRIME, shape, explanations)
        assert (len(model.variables), len(model.clauses), model.rank, model.resets) == (84 + len(mask), 165, 6, 256)
        result = model.solve(began + 1_000)
        save(f'decision_{arm}', {'erased': sorted(mask), 'decision': result,
                                 'source_sha256': {str(p.relative_to(ROOT)): digest(p) for p in (W398, W414)}})
        print(arm, 'faces visited', len(result['faces']), 'field calls', result['field_calls'],
              'witnesses', len(result['witnesses']), flush=True)
    save('target_timing', {'search_cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})


def audit():
    began, wall = process_time(), monotonic()
    independent, shape, _ = independent_inventory()
    masks, explanations = registered(shape)
    arms = {}
    for arm, mask in masks.items():
        record = load(RESULTS / f'decision_{arm}.json')
        assert {(p, t) for p, t in record['erased']} == mask
        assert all(digest(ROOT / path) == pin for path, pin in record['source_sha256'].items())
        rows = erase(independent.rows, mask)
        result = record['decision']
        try:
            arms[arm] = audit_faces(independent.words, rows, PRIME, shape, explanations,
                                    result, began + 160, all_short=all(
                                        reason['kind'].startswith('registered') for reason in result['reasons']))
        except BudgetReached:
            arms[arm] = {'status': 'UNKNOWN', 'reason': 'replay CPU cap'}
        print(arm, arms[arm], flush=True)
    save('audit', {'arms': arms, 'replay_cpu_seconds': process_time() - began,
                   'wall_seconds': monotonic() - wall})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('tiny3', 'tiny5', 'controls', 'target', 'audit'))
    name = parser.parse_args().stage
    if name.startswith('tiny'):
        tiny(int(name[-1]))
    else:
        globals()[name]()
