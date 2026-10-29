"""Close the stopped pilot, regenerate its report, and audit existing outputs only."""
import json
import math
import os
import platform
import statistics
from pathlib import Path

import experiment as experiment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    clock = experiment.clock('delivery before closed-output audit')
    pilot = json.loads((HERE / 'PILOT.json').read_text())
    assert pilot['decision'] == 'TOO_WEAK_TO_TELL' and not pilot['passed']
    assert pilot['all_exactly_one']
    assert not (HERE / 'PROTOCOL.json').exists()
    assert not (HERE / 'OUTPUT_SEAL.json').exists()
    assert not (HERE / 'AUDIT.json').exists()
    assert not list((HERE / 'generated').glob('main_*'))
    rows = experiment.grade(HERE / 'generated/pilot_seal.json', 16)
    assert rows == pilot['rows']
    rehearsal_rows = experiment.grade(HERE / 'generated/rehearsal_seal.json', 8)
    assert all(r['exact_planted_keys'] == 1 for r in rows + rehearsal_rows)
    observed_counts = []
    for row in rows:
        packet = json.loads((HERE / 'generated' / row['packet']).read_text())
        observed = len(set(sum(packet['cipher'], [])))
        observed_counts.append({'pair': row['pair'], 'mode': row['mode'],
            'fraction': row['fraction'], 'observed': observed, 'n': row['n'],
            'raw_labelling_orbit_size': math.factorial(row['n'] - observed)})
    assert all(r['raw_labelling_orbit_size'] == 1 for r in observed_counts)
    # Keep the actual pilot classifier and stop decision separate. A 4-pair
    # descriptive sign split is not a 12-pair main verdict.
    summary = experiment.summarize(rows)
    summary['verdict'] = 'TOO_WEAK_TO_TELL'
    summary['main_verdict'] = None
    summary['stage'] = 'mandatorily stopped after four-pair pilot'
    summary['observed_label_counts'] = observed_counts
    summary['all_labelling_orbits_trivial'] = True
    summary['pilot_exact_planted_keys'] = sum(r['exact_planted_keys'] for r in rows)
    summary['pilot_physical_ticks'] = sum(z['ticks'] for r in rows for z in r['independent_replays'])
    summary['rehearsal_physical_ticks'] = sum(z['ticks'] for r in rehearsal_rows for z in r['independent_replays'])
    summary['total_non_tiny_witnesses'] = len(rows) + len(rehearsal_rows)
    summary['timing_details'] = []
    for fraction in experiment.FRACTIONS:
        for mode in experiment.MODES:
            cell = [r for r in rows if r['fraction'] == fraction and r['mode'] == mode]
            summary['timing_details'].append({'fraction': fraction, 'mode': mode,
                'median_build_s': statistics.median(r['build_s'] for r in cell),
                'median_load_s': statistics.median(r['load_s'] for r in cell),
                'median_first_s': statistics.median(r['first_search_s'] for r in cell),
                'median_uniqueness_query_s': statistics.median(r['query_times_s'][1] for r in cell),
                'median_all_search_s': statistics.median(sum(r['query_times_s']) for r in cell),
                'median_whole_s': statistics.median(r['whole_s'] for r in cell)})
    experiment.dump(HERE / 'ASSESSMENT.json', summary)
    experiment.dump(HERE / 'CODE_AND_ENVIRONMENT.json', {
        'code_at_pilot_and_delivery': experiment.code_hashes(),
        'source': 'results/lf_reader_known_text_cnf_benchmark_20261029/experiment.py',
        'source_copy_digest': experiment.digest(HERE / 'encoding308.py'),
        'source_copy_matches': (HERE / 'encoding308.py').read_bytes() ==
                              (ROOT / 'results/lf_reader_known_text_cnf_benchmark_20261029/experiment.py').read_bytes(),
        'python': platform.python_version(), 'platform': platform.platform(),
        'own_nice': os.getpriority(os.PRIO_PROCESS, 0),
        'worker_policy': 'One single-threaded child at a time; supervising parent blocks on IPC; all children joined.',
        'initial_launch_note': 'An initial os.nice(10) increment was sandbox-denied before stage1 began. The inherited own nice level was already 10; the runnable code asserts that value instead.',
        'prepilot_development': 'After a passed rehearsal, a pilot-wide deadline guard was added; the entire preparation and both throwaway pairs were rerun before the pilot. No mismatch or rehearsal failure occurred.',
        'delivery_metadata_correction': 'The first finish.py invocation passed all closed-output key/seed/physical checks, then failed a new assertion that every packet observes all N card labels. Two half packets observe 11/12 labels; one absent label has factorial(1)=1 labelling orbit. The metadata assertion/report wording were corrected and the same seals re-audited. No solver, class-count, rehearsal or physical replay result changed.',
        'input_discovery_deviation': 'An initial depth-three repository-wide AGENTS.md filename discovery was broader than the exact-path research rule. It printed only the root AGENTS.md; no scratch/results input file content or hash was opened by that discovery. Subsequent research file reads were explicitly allowlisted, and no prohibited private fixture was opened/hashed/searched.',
        'no_main_seeds_generated': list(range(318000000, 318000012)),
        'timing_clock': clock['awake_clock']})
    table = experiment.report_text(summary, 'stopped power pilot')
    # This exact common table/pair writer was exercised in both rehearsals.
    (HERE / 'PILOT_TABLE.md').write_text(table)
    experiment.clock('delivery closed-output audit checkpoint')
    experiment.manifest()


if __name__ == '__main__':
    main()
