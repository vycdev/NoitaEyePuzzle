"""Adaptive explanatory control: preserve the already identified boundary witness."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import random
import re
import sys
import time

import prefix_grammar_diagnostic as core

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_CORE = '87678dcc4cb36d93186d06978fbda5841bbcc07ea0e122fd6c653817bc0c9960'
SETTINGS = {
    'fixed_original_prefix_trigrams': 7,
    'selection_of_prefix_length': 'Explicitly adaptive explanatory test: preceding completed diagnostic found that all four known survivors/all eight bodies have a boundary-synchronizing reversed suffix of at most21 digits, i.e. the first7original trigrams. No claim of a new blind hypothesis.',
    'null': 'Keep the first7 original trigrams in each body; independently uniformly permute the remaining exact multiset, rejecting adjacent equal labels including the fixed/movable boundary.',
    'menu_and_statistics': 'Same entire50 escape/direction settings; primary all8parse+pooled29leaves, secondaryall8parse. Report both without selecting a winner.',
    'replicates': 1999, 'seed': 2026100543, 'max_draws_per_body': 1000,
    'soft_wall_seconds': 50,
    'prediction': 'Every null replicate must retain at least the four original parse survivors because the fixed prefix synchronizes the reversed parser to its boundary independently of the rest. Full29leaf coverage is evaluated separately; it is not implied by the synchronization proof.',
    'decision': 'Explanatory conditional-null diagnostic only. Completion compatibility and Monte Carlo frequencies do not identify a cipher or language. Any cap remainsUNKNOWN; no inference from an incomplete null sample.',
    'scope': 'Isolated reused first8 only, no markers/ninth/private/corpus. Fixedprefix length is derived from previous observed outcomes. Null still discards longer serial and cross-body dependence.'
}


def main():
    if sys.flags.optimize:
        raise ValueError('optimized mode forbidden')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', required=True)
    args = ap.parse_args()
    out = (ROOT / args.output).resolve()
    out.relative_to(ROOT)
    core_path = Path(core.__file__)
    if core.sha(core_path.read_bytes()) != EXPECTED_CORE:
        raise ValueError('core source changed')
    controls = ROOT / 'results/prefix_grammar_diagnostic_controls_v1/COMPLETION.json'
    gate = json.loads(controls.read_text())
    if gate['status'] != 'PASS' or gate['source_sha256'] != EXPECTED_CORE:
        raise ValueError('controls gate')
    prior = ROOT / 'results/prefix_grammar_diagnostic_actual_v1/COMPLETION.json'
    prior_receipt = json.loads(prior.read_text())
    if prior_receipt['status'] != 'COMPLETE' or prior_receipt['source_sha256'] != EXPECTED_CORE:
        raise ValueError('prior diagnostic gate')
    brief = (ROOT / 'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    expected_input = re.search(r'^SHA256: ([0-9a-f]{64})$', brief, re.M).group(1)
    source_sha = core.sha(Path(__file__).read_bytes())
    marker = {'settings': SETTINGS, 'source_sha256': source_sha,
              'core_source_sha256': EXPECTED_CORE, 'input_expected_sha256': expected_input,
              'control_receipt_sha256': core.sha(controls.read_bytes()),
              'prior_completion_sha256': core.sha(prior.read_bytes())}
    out.mkdir(parents=True, exist_ok=False)
    core.save(out / 'STARTED.json', marker)
    began = time.monotonic()
    raw = (ROOT / 'scratch/luna_first_eight_input_v1.json').read_bytes()
    if core.sha(raw) != expected_input:
        raise ValueError('input hash mismatch')
    rows = json.loads(raw)['body_rows']
    bodies = [body for _, body in rows]
    if len(bodies) != 8 or sum(map(len, bodies)) != 914:
        raise ValueError('input shape')
    if any(type(c) is not int or not 0 <= c <= 82 for body in bodies for c in body):
        raise ValueError('input alphabet')
    if not all(core.no_adjacent_equal(body) for body in bodies):
        raise ValueError('input conditioning property')
    tables = core.make_tables()
    observed = core.evaluate(bodies, tables, details=True)
    # Establish the actual fixed-prefix invariant before any randomization.
    witnesses = []
    for setting in observed['survivors']:
        if not setting['reverse']:
            raise ValueError('fixed-original-prefix proof requires reversed setting')
        lengths = [core.shortest_boundary_suffix(core.stream_for(body, True), tuple(setting['escape']))
                   for body in bodies]
        if any(n is None or n > 3 * SETTINGS['fixed_original_prefix_trigrams'] for n in lengths):
            raise ValueError('observed survivor lacks the declared fixed-prefix witness')
        witnesses.append({'escape': setting['escape'], 'shortest_boundary_suffix_digits': lengths})
    core.save(out / 'observed.json', {'observed': observed, 'fixed_prefix_witnesses': witnesses})
    rng = random.Random(SETTINGS['seed'])
    records = []
    status, failure = 'COMPLETE', None
    size = SETTINGS['fixed_original_prefix_trigrams']
    for index in range(SETTINGS['replicates']):
        if time.monotonic() - began >= SETTINGS['soft_wall_seconds']:
            status = 'UNKNOWN_TIME_CAP'
            break
        shuffled, attempts = [], []
        for body_index, body in enumerate(bodies):
            sample = None
            for draws in range(1, SETTINGS['max_draws_per_body'] + 1):
                tail = list(body[size:])
                rng.shuffle(tail)
                candidate = body[:size] + tail
                if core.no_adjacent_equal(candidate):
                    sample = candidate
                    break
            attempts.append(draws)
            if sample is None:
                status = 'UNKNOWN_REJECTION_CAP'
                failure = {'replicate': index, 'body_index': body_index, 'draws': draws}
                break
            if Counter(sample) != Counter(body) or sample[:size] != body[:size]:
                raise ValueError('conditional shuffle changed invariants')
            shuffled.append(sample)
        if status != 'COMPLETE':
            break
        score = core.evaluate(shuffled, tables)
        if score['parse_count'] < observed['parse_count']:
            raise ValueError('exact boundary implication violated')
        records.append({'index': index, **score, 'draws_per_body': attempts})
    core.save(out / 'null_records.json', records)
    result = {'status': status, 'input_sha256': expected_input,
              'completed_replicates': len(records), 'rejection_failure': failure,
              'observed_parse_count': observed['parse_count'],
              'observed_full_coverage_count': observed['full_coverage_count'],
              'inference': None, 'elapsed_seconds': time.monotonic() - began,
              'scope': SETTINGS['scope']}
    if status == 'COMPLETE':
        result['inference'] = {field: core.tail_summary([r[field] for r in records], observed[field])
                               for field in ('parse_count', 'full_coverage_count')}
    core.save(out / 'result.json', result)
    core.save(out / 'COMPLETION.json', {'status': status, 'source_sha256': source_sha,
        'result_sha256': core.sha((out / 'result.json').read_bytes()),
        'observed_sha256': core.sha((out / 'observed.json').read_bytes()),
        'null_records_sha256': core.sha((out / 'null_records.json').read_bytes()),
        'goal': 'ACTIVE_UNSOLVED'})
    print(json.dumps(result))


if __name__ == '__main__':
    main()
