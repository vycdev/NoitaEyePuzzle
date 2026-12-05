"""Freeze W398's two endpoint masks, qualify, solve and independently replay."""

import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from subprocess import check_output
import sys
from time import monotonic, process_time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W398'))
from column_transport import (Inventory, bind, bitmap, independent_inventory, reconstruct)
from mask_audit import independent_census, rejected, short_w371_integer, verify_support
from run import SEED, paired_plant
from projected import verify as verify_w371
from commute_linear import BudgetReached
from w357_controls import direct_trace, literal_oracle

from dihedral414 import MaskedModel, erase, solve
from replay414 import ProofTrace, physical_replay, verify_faces


RESULTS = ROOT / 'results/work/W414'
UPPER = ROOT / 'results/work/W398/target_audit.json'
PRIOR = ROOT / 'results/work/W371/target.json'
ARMS = ('unmasked', 'earlier', 'later')


def load(name):
    return json.loads((RESULTS / f'{name}.json').read_text())


def save(name, value):
    data = json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n'
    assert len(data.encode()) < 2 ** 20
    (RESULTS / f'{name}.json').write_text(data, encoding='utf-8')


def pins():
    pinned = json.loads(UPPER.read_text())
    for path, digest in pinned['input_sha256'].items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() == digest
    columns = pinned['alternatives']['columns']
    assert len(columns) == len(set(columns)) == pinned['upper'] == 24
    return pinned, columns


def endpoint_arms(selected):
    assert all(a < b for a, b in selected)
    return {'unmasked': frozenset(), 'earlier': frozenset(a for a, _ in selected),
            'later': frozenset(b for _, b in selected)}


def unit_inventory():
    began, wall = process_time(), monotonic()
    pinned, columns = pins()
    primary, shape = reconstruct()
    other, csv_shape, maps = independent_inventory()
    assert shape == csv_shape and primary.words == other.words and primary.rows == other.rows
    selected = tuple(shape[1][k] for k in columns)
    masks = endpoint_arms(selected)
    assert len(shape[1]) == 258
    assert all(1 <= time <= len(primary.rows[p]) for mask in masks.values() for p, time in mask)
    forest = Inventory(bind(shape, primary.rows), 83)
    local = {}
    for name, cut in (('unmasked', 0), ('pair_deleted', bitmap(columns))):
        signs, exact = independent_census(maps, 83, cut)
        assert forest.census(cut) == exact
        assert len(exact) == pinned['upper_checks'] == 55
        local[name] = {'signs': signs, 'collision_subsets': sum(bool(pairs) for pairs in exact),
                       'collision_equalities': sum(map(len, exact)),
                       'decisions': [{'runs': subset, 'collision_count': len(pairs)}
                                     for subset, pairs in zip(forest.subsets, exact)]}
    assert local['unmasked']['collision_subsets'] == 25
    assert local['unmasked']['collision_equalities'] == pinned['baseline_collisions'] == 1200
    assert local['pair_deleted']['collision_subsets'] == 0
    assert [list(pair) for pair in local['pair_deleted']['signs']] == pinned['alternatives']['signs']
    proof = short_w371_integer(csv_shape, maps)
    assert json.loads(json.dumps(proof)) == pinned['published_integer_certificate']
    assert verify_support(maps, 83, proof)
    baseline = json.loads(PRIOR.read_text())['stages']['full_quotient']
    assert baseline['status'] == 'UNSAT'
    old_replay = verify_w371(other, baseline['certificate'], began + 60)
    assert old_replay == baseline['independent_replay']
    receipt = {'catalogue': 'january_50_5', 'pinned_columns': columns, 'selected_pairs': selected,
               'masks': {name: sorted(mask) for name, mask in masks.items()}, 'local': local,
               'steps': len(primary.steps), 'actions': len(primary.actions), 'ties': len(primary.clauses),
               'baseline_w371_integer': proof, 'baseline_w371_quotient': old_replay,
               'pinned_audit_sha256': sha256(UPPER.read_bytes()).hexdigest(),
               'carrier_sha256': {path: h for path, h in pinned['input_sha256'].items()
                                  if path.startswith('data/derived/')},
               'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall}
    save('inventory', receipt)
    return receipt


def mask_canonical(rows, cell):
    chart = {}
    return tuple(tuple(None if (p, t) == cell else chart.setdefault(g, len(chart))
                       for t, g in enumerate(row, 1)) for p, row in enumerate(rows))


def qualify_tiny(prime):
    began, wall = process_time(), monotonic()
    words, possible, previous_legal = literal_oracle(prime)
    moves = [tuple((sign * x + offset) % prime for x in range(prime))
             for sign, offset in product((-1, 1), range(prime))]
    literal_runs = [tuple(direct_trace(word, prime, chosen) for word in words)
                    for chosen in product(moves, repeat=2)]
    stats = Counter()
    for (i, j), traces in possible.items():
        selected = words[i], words[j]
        constant = tuple((0,) * len(word) for word in selected)
        cells = [(p, t) for p, word in enumerate(selected) for t in range(1, len(word) + 1)]
        for cell in cells:
            legal = {mask_canonical((trace[i], trace[j]), cell) for trace in literal_runs}
            cases = {mask_canonical(rows, cell) for rows in traces | {constant}}
            assert legal <= cases
            stats['unmasked_trace_erasures'] += len(traces) + 1
            stats['repaired_preimages'] += sum(mask_canonical(rows, cell) in legal for rows in
                                               traces - previous_legal[i, j])
            for rows in sorted(cases, key=repr):
                stats['masked_patterns'] += 1
                stats['one_retained_name'] += len({g for row in rows for g in row if g is not None}) == 1
                model = MaskedModel(selected, rows, prime)
                result = solve(model, process_time() + 2)
                assert result['status'] == ('SAT' if rows in legal else 'UNSAT'), (selected, rows, result)
                stats[result['status']] += 1
                trace = ProofTrace(selected, rows, prime)
                checked = verify_faces(trace, result, process_time() + 2)
                for key in ('row_terms', 'finite_charts'):
                    stats[key] += checked.get(key, 0)
                if result['status'] == 'SAT':
                    witness = result['witness']
                    physical_replay(selected, rows, prime, witness)
                    if not stats['corrupt_witness_rejected']:
                        bad = deepcopy(witness)
                        bad['predictions'][0][2] = (bad['predictions'][0][2] + 1) % prime
                        assert rejected(lambda: physical_replay(selected, rows, prime, bad))
                        stats['corrupt_witness_rejected'] += 1
                elif not stats['corrupt_proof_rejected']:
                    bad = {**result, 'faces': result['faces'][:-1]}
                    assert rejected(lambda: verify_faces(trace, bad, process_time() + 2))
                    stats['corrupt_proof_rejected'] += 1
    return {'prime': prime, 'word_pairs': len(possible), **stats,
            'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall}


def sparse_controls(words, masks, arms=ARMS, required_unsupplied=6):
    began, wall = process_time(), monotonic()
    actions = tuple(dict.fromkeys(action for word in words for action in word))
    rng = Random(SEED)
    packets = []
    totals = Counter()
    for draw in range(1, 65):
        packet = paired_plant(words, actions, rng)
        if packet is None:
            continue
        legal, arbitrary, planted = packet
        planted = {**planted, 'top': planted['start']}
        entry = {'draw': draw, 'arms': {}}
        for name in arms:
            entry['arms'][name] = {}
            for label, rows in (('legal', legal), ('arbitrary', arbitrary)):
                retained = erase(rows, masks[name])
                if label == 'legal':
                    supplied = physical_replay(words, retained, 83, planted, predict=False)
                    assert all(legal[p][t - 1] == g for p, t, g in supplied['latent_predictions'])
                    totals[name, 'supplied'] += 1
                model = MaskedModel(words, retained, 83)
                outcome = solve(model, process_time() + 20)
                trace = ProofTrace(words, retained, 83)
                proof = verify_faces(trace, outcome, process_time() + 20)
                if outcome['status'] == 'SAT':
                    replay = physical_replay(words, retained, 83, outcome['witness'])
                else:
                    replay = None
                assert label != 'legal' or outcome['status'] != 'UNSAT'
                totals[name, f'{label}_{outcome["status"]}'] += 1
                entry['arms'][name][label] = {'status': outcome['status'], 'proof': proof, 'physical': replay}
        packets.append(entry)
        if len(packets) == 8:
            break
    assert len(packets) == 8
    assert all(totals[name, 'supplied'] == 8 and totals[name, 'legal_SAT'] >= required_unsupplied for name in arms)
    return {'seed': SEED, 'packets': packets,
            'totals': {name: {trial: count for (arm, trial), count in totals.items() if arm == name} for name in arms},
            'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall}


def own_masks(receipt, shape):
    _, columns = pins()
    pairs = tuple(shape[1][c] for c in columns)
    masks = endpoint_arms(pairs)
    assert receipt['selected_pairs'] == json.loads(json.dumps(pairs))
    assert receipt['masks'] == json.loads(json.dumps({arm: sorted(mask) for arm, mask in masks.items()}))
    return masks


def target():
    began, wall = process_time(), monotonic()
    assert load('tiny5')['corrupt_proof_rejected'] == 1
    assert load('tiny3')['corrupt_witness_rejected'] == 1
    assert len(load('controls')['packets']) == 8
    primary, shape = reconstruct()
    masks = own_masks(load('inventory'), shape)
    for arm in ARMS:
        arm_began = process_time()
        model = MaskedModel(primary.words, erase(primary.rows, masks[arm]), 83)
        outcome = solve(model, min(began + 3590, arm_began + 1190))
        outcome.update(arm=arm, observations=len(model.steps), actions=len(model.actions),
                       retained_names=len(model.cards), anonymous_sites=len(model.erased),
                       utc=check_output(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], text=True).strip(),
                       arm_cpu_seconds=process_time() - arm_began, cumulative_cpu_seconds=process_time() - began,
                       cumulative_wall_seconds=monotonic() - wall)
        save(f'decision_{arm}', outcome)
        print(arm, outcome['status'], len(outcome['faces']), 'faces', flush=True)


def audit():
    began, wall = process_time(), monotonic()
    csv, shape, _ = independent_inventory()
    masks = own_masks(load('inventory'), shape)
    arms = {}
    for arm in ARMS:
        outcome = load(f'decision_{arm}')
        retained = erase(csv.rows, masks[arm])
        trace = ProofTrace(csv.words, retained, 83)
        assert outcome['anonymous_sites'] == len(trace.erased)
        assert outcome['retained_names'] == len(trace.named)
        try:
            replay = verify_faces(trace, outcome, began + 590)
            physical = physical_replay(csv.words, retained, 83, outcome['witness']) if outcome['status'] == 'SAT' else None
            status = outcome['status']
        except BudgetReached:
            status, replay, physical = 'UNKNOWN', {'reason': 'replay CPU cap'}, None
        arms[arm] = {'status': status, 'proof': replay, 'physical': physical}
    save('audit', {'arms': arms, 'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print(arms, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('inventory', 'tiny3', 'tiny5', 'controls', 'target', 'audit'))
    stage = parser.parse_args().stage
    if stage == 'inventory':
        receipt = unit_inventory()
        print({name: len(coords) for name, coords in receipt['masks'].items()}, flush=True)
    elif stage.startswith('tiny'):
        receipt = qualify_tiny(int(stage[-1]))
        save(stage, receipt)
        print(receipt, flush=True)
    elif stage == 'controls':
        primary, shape = reconstruct()
        receipt = sparse_controls(primary.words, own_masks(load('inventory'), shape))
        save(stage, receipt)
        print(receipt['totals'], flush=True)
    else:
        globals()[stage]()


if __name__ == '__main__':
    main()
