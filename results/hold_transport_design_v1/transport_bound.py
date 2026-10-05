"""All-label resource inequality and synthetic soundness controls."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sys
import time
from fractions import Fraction
from math import ceil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PAIR_SOURCE = ROOT / 'results' / 'hold_assignment_bound_optimized_v1' / 'optimized_calibrate.py'
EXACT_SOURCE = ROOT / 'results' / 'hold_assignment_bound_design_v1' / 'bound_design.py'
PHYSICAL_SOURCE = ROOT / 'results' / 'hold_assignment_physical_calibration_v1' / 'calibrate.py'
STARTED = HERE / 'STARTED.json'


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f'cannot load frozen source {path}')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def all_label_resource_bound(labels, times):
    """ceil(sum_x min_L |T_x mod L|/L), an assignment-wide lower bound."""
    labels = tuple(labels)
    n = len(labels)
    terms = {}
    for label in labels:
        best = min(Fraction(len({t % length for t in times[label]}), length)
                   for length in range(1, n + 1))
        terms[label] = best
    total = sum(terms.values(), Fraction(0, 1))
    return ceil(total), {'exact_fraction': f'{total.numerator}/{total.denominator}',
                         'label_term_min_max': [
                             f'{min(terms.values()).numerator}/{min(terms.values()).denominator}',
                             f'{max(terms.values()).numerator}/{max(terms.values()).denominator}'],
                         'labels_counted_once': n}


def verify_explicit_witness(times, cycles):
    support = 0
    rows = []
    seen = set()
    for cycle in cycles:
        length = len(cycle)
        if length == 1:
            addresses = {cycle[0]: 0}
        else:
            # The good planted block uses eight consecutive singleton times;
            # address each label by its event residue to align all outputs.
            addresses = {label: label % length for label in cycle}
        if sorted(addresses.values()) != list(range(length)):
            raise AssertionError(('witness addresses are not bijective', cycle, addresses))
        union = set()
        for label in cycle:
            if label in seen:
                raise AssertionError(('label reused in witness', label))
            seen.add(label)
            union.update((event - addresses[label]) % length for event in times[label])
        support += len(union)
        rows.append({'cycle_length': length, 'labels': list(cycle),
                     'addresses': {str(k): v for k, v in addresses.items()},
                     'residue_union': sorted(union), 'support': len(union)})
    if seen != set(times):
        raise AssertionError('witness does not cover every label')
    return support, rows


def verify_menu():
    if not STARTED.is_file():
        raise RuntimeError('missing frozen synthetic STARTED marker')
    menu = json.loads(STARTED.read_text(encoding='utf-8-sig'))
    expected = {
        'source_sha256': sha(Path(__file__)),
        'pair_bound_source_sha256': sha(PAIR_SOURCE),
        'exact_oracle_source_sha256': sha(EXACT_SOURCE),
        'physical_generator_source_sha256': sha(PHYSICAL_SOURCE),
        'seed': 20261005,
        'random_cases': 20,
        'time_cap_seconds': 60,
        'scope': 'synthetic only; no actual/private/corpus/ninth/numeric archive inputs',
    }
    for key, value in expected.items():
        if menu.get(key) != value:
            raise RuntimeError(f'frozen menu mismatch for {key}')
    return menu


def main():
    if sys.flags.optimize:
        raise RuntimeError('optimized Python forbidden')
    started = time.perf_counter()
    menu = verify_menu()
    pair = load_module('frozen_pairwise_bound', PAIR_SOURCE)
    reference = load_module('frozen_exact_small_oracle', EXACT_SOURCE)
    physical = load_module('frozen_physical_generator', PHYSICAL_SOURCE)

    # Constructed strict-improvement event sets. This is a mathematical
    # synthetic instance; it is not claimed to be a transcript of a physical
    # event sequence. The explicit cycle/address witness below has support 75.
    n = 82
    labels = list(range(n))
    times = {x: set(range(n)) if x < 74 else {x} for x in labels}
    old8, old_meta = pair.optimized_bound(labels, times)
    resource, resource_meta = all_label_resource_bound(labels, times)
    cycles = [[x] for x in range(74)] + [list(range(74, 82))]
    witness_support, witness_rows = verify_explicit_witness(times, cycles)
    if (old8, resource, witness_support) != (18, 75, 75):
        raise AssertionError(('strict case changed', old8, resource, witness_support))
    if resource <= old8 or resource > witness_support:
        raise AssertionError(('resource bound did not strictly improve/soundly fit', resource, old8, witness_support))

    # Frozen-seed tiny exact controls compare both necessary bounds to the
    # exhaustive original orbit/partition/address oracle.
    rng = random.Random(menu['seed'])
    pair_tiny = []
    for _ in range(menu['random_cases']):
        size = rng.randrange(2, 7)
        labs = list(range(size))
        tiny_times = {}
        for label in labs:
            tiny_times[label] = {t for t in range(9) if rng.randrange(2)}
            if not tiny_times[label]:
                tiny_times[label] = {rng.randrange(9)}
        resource_value, _ = all_label_resource_bound(labs, tiny_times)
        old_value, _ = pair.optimized_bound(labs, tiny_times)
        # Use the frozen reference's exact small oracle, not a new estimator.
        exact = reference.exact_small(labs, tiny_times)
        if resource_value > exact or old_value > exact:
            raise AssertionError(('necessary bound exceeds exact optimum', size, resource_value, old_value, exact))
        pair_tiny.append({'n': size, 'resource': resource_value, 'pair8': old_value, 'exact': exact})

    # Replay the identical literal support-27 physical synthetic plant used by
    # the previous frozen calibration; retain this positive soundness guard.
    physical_times, physical_meta = pair.make_physical_fixture(physical)
    physical_labels = sorted(physical_times)
    physical_resource, physical_resource_meta = all_label_resource_bound(physical_labels, physical_times)
    physical_pair8, physical_pair_meta = pair.optimized_bound(physical_labels, physical_times)
    if physical_resource > physical_meta['support'] or physical_pair8 > physical_meta['support']:
        raise AssertionError(('bound exceeds planted physical support', physical_resource, physical_pair8, physical_meta))

    elapsed = time.perf_counter() - started
    if elapsed > menu['time_cap_seconds']:
        raise RuntimeError(('synthetic control cap exceeded', elapsed))
    result = {
        'status': 'PASS', 'seed': menu['seed'], 'scope': menu['scope'],
        'all_label_inequality': {
            'derivation': 'For cycle C of length L, c_C >= max_x m_x(L) >= sum_{x in C}m_x(L)/L. Sum over cycles and lower each label term by min_L m_x(L)/L; ceil the rational sum.',
            'strict_synthetic_case': {
                'n': n, 'event_set_rule': 'labels 0..73 have T={0..81}; labels 74..81 have singleton T={label}',
                'prior_pair8_bound': old8, 'prior_designated_labels': old_meta['designated'],
                'resource_bound': resource, 'resource_fraction': resource_meta['exact_fraction'],
                'explicit_witness_support': witness_support,
                'witness_cycles': witness_rows,
                'strict_improvement': resource > old8,
            },
        },
        'tiny_exact_controls': {'count': len(pair_tiny), 'resource_and_pair8_below_exact': True,
                                'cases': pair_tiny},
        'physical_support27_positive': {
            **physical_meta, 'resource_bound': physical_resource,
            'resource_fraction': physical_resource_meta['exact_fraction'],
            'pair8_bound': physical_pair8, 'pair8_metadata': physical_pair_meta,
            'both_bounds_le_planted_support': True,
        },
        'elapsed_seconds': round(elapsed, 6),
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
