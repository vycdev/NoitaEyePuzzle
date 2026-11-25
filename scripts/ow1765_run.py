"""Run the frozen copy-window width experiment and its gated follow-ups."""

from collections import Counter
import json
import os
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/oraclewidth_1765'
OUT = ROOT / 'results/oraclewidth_1765_20261125'
LEDGER = ('notes/IDEAS.md', 'data/research-map.json')


def remaining():
    start = read(OUT / 'START.json')
    budget = start['hard_awake_seconds'] - (awake() - start['start_awake'])
    if budget <= 0:
        raise TimeoutError('Step 1765 exhausted its 9,000 awake seconds')
    return budget


def checkpoint(name, **fields):
    remaining()
    times = os.times()
    cpu = times.user + times.system + times.children_user + times.children_system
    row = dict(utc=utc(), awake_seconds=round(awake() - read(OUT / 'START.json')['start_awake'], 3),
               cpu_seconds=round(cpu, 3), **fields)
    write(OUT / f'{name}.json', row)
    print(name, row['status'], row['cpu_seconds'], 'CPU s', flush=True)
    return row


def begin(name, **fields):
    assert not (OUT / f'{name}_START.json').exists()
    checkpoint(f'{name}_START', status='RUNNING', free_bytes=free_disk(), **fields)


def normalized(value):
    return json.loads(json.dumps(value))


def stage0(verify_only=False):
    import sq1764_measure as previous_measure
    import sq1764_replay
    import sq1764_run as previous
    from ct1761_measure import trim
    from cz1759_packets import detector
    from ow1765_measure import alignment, arm_windows, fit, measure, oracle_windows

    if not verify_only:
        begin('STAGE0')
    result, protocol, commit = sq1764_replay.verify_protocol()
    audit = sq1764_replay.audit(result, protocol)
    assert audit['held_out_pair_calls_recounted'] == 200
    old = {name: read(ROOT / spec['path']) for name, spec in result['generated'].items()}
    fit_checks = 0
    for pair in previous_measure.PAIRS:
        for language in previous_measure.LANGUAGES:
            samples = [previous_measure.vectors(old['calibration'], language, law) for law in pair]
            assert previous_measure.fit(*samples) == fit(*samples)
            fit_checks += 1
    plants = previous.Plants()
    checks, counts = [], Counter()
    with patch('cz1759_packets.WORK', previous.WORK):
        for row, case in zip(old['holdout'], old['fresh_packets'], strict=True):
            if not verify_only:
                remaining()
            assert row['tag'] == case['tag']
            cipher = case['packet']['ciphertext']
            maximal = detector(cipher)
            assert normalized(maximal) == case['maximal']
            oracle = oracle_windows(case['packet'], case['key'], plants.copies)
            arms = arm_windows(oracle, maximal)
            assert arms['C'] == trim(maximal, *previous_measure.TRIM)
            measured = normalized(measure(cipher, arms['C']))
            assert all(measured[k] == v for k, v in row['stats'].items())
            found = alignment(oracle, arms['C'])
            for item in found:
                a, u, b, v, count = item['window']
                cells = {(a, u + k, b, v + k) for k in range(count)}
                expected = []
                for index, (i, s, j, t, width) in enumerate(oracle):
                    overlap = cells & {(i, s + k, j, t + k) for k in range(width)}
                    if overlap:
                        expected.append((index, len(overlap)))
                assert expected == [(m['oracle'], m['overlap']) for m in item['matches']]
                kind = ('subset' if any(m['overlap'] == count for m in item['matches'])
                        else 'overlap' if expected else 'unmatched')
                counts[kind] += 1
                item['class'] = kind
            checks.append(dict(tag=case['tag'], oracle_windows=len(oracle), detections=found))
    verified = dict(audit, detector_replays=len(checks), archived_stats_replayed=len(checks),
                    six_stat_fit_replays=fit_checks, chart_arrows_and_equal_letters_verified=True,
                    oracle_windows=sum(c['oracle_windows'] for c in checks),
                    alignment_counts=dict(counts))
    status = 'PASS' if not counts['unmatched'] else 'FAIL'
    if verify_only:
        saved = read(OUT / 'STAGE0.json')
        assert saved['status'] == status and saved['archived_protocol_commit'] == commit
        assert all(saved[k] == v for k, v in verified.items())
        verify(saved['details'])
        assert read(ROOT / saved['details']['path']) == checks
        print(f'Stage 0 reproduced: {status}, {audit["held_out_pair_calls_recounted"]} calls, '
              f'{len(checks)} packets, {counts["unmatched"]} unmatched detections.')
        return
    details = WORK / 'archived_alignment.json'
    write(details, checks)
    checkpoint('STAGE0', status=status, ledger_paths=LEDGER, earlier_exact_test=False,
               archived_protocol_commit=commit, **verified, details=pin(details),
               eye_source_reads=0, solver_runs=0)


def diagnose():
    import sq1764_replay
    from ct1761_measure import trim
    from sq1764_measure import TRIM
    from sq1764_run import HISTORY

    stage = read(OUT / 'STAGE0.json')
    begin('STAGE0_DIAGNOSTIC', archived_gate=stage['status'])
    verify(stage['details'])
    result, _, _ = sq1764_replay.verify_protocol()
    saved = result['generated']['fresh_packets']
    verify(saved)
    archived = read(ROOT / saved['path'])
    alignment = read(ROOT / stage['details']['path'])
    copies = read(HISTORY / 'PROTOCOL.json')['framing']['planted_windows']

    # Compare the actual pairs of positions joined by the planted copies.
    # Membership is independent of detector coordinates or glyph names.
    planted_cells = {(i, s + k, j, t + k)
                     for i, s, j, t, width in copies for k in range(width)}
    extras, by_law, by_language = [], Counter(), Counter()
    for case, receipt in zip(archived, alignment, strict=True):
        remaining()
        tag = case['tag']
        assert tag == receipt['tag']
        windows = trim(case['maximal'], *TRIM)
        assert normalized(windows) == [hit['window'] for hit in receipt['detections']]
        text = case['key']['plaintext']
        for i, s, j, t, width in windows:
            if any((i, s + k, j, t + k) in planted_cells for k in range(width)):
                continue
            unequal = [k for k in range(width) if text[i][s + k] != text[j][t + k]]
            extras.append(dict(tag=tag, window=[i, s, j, t, width], unequal_offsets=unequal))
            _, language, _, law = tag.split('/')
            by_law[law] += 1
            by_language[language] += 1
    assert len(extras) == stage['alignment_counts'].get('unmatched', 0)
    assert [(row['tag'], hit['window']) for row in alignment for hit in row['detections']
            if hit['class'] == 'unmatched'] == [(row['tag'], row['window']) for row in extras]
    owned_bytes = sum(path.stat().st_size for path in WORK.rglob('*') if path.is_file())
    checkpoint('STAGE0_DIAGNOSTIC', status='CONFIRMED', archived_packets=len(archived),
               retained_windows=sum(len(row['detections']) for row in alignment),
               unmatched_windows=len(extras), packets_with_unmatched=len({x['tag'] for x in extras}),
               unmatched_with_unequal_letters=sum(bool(x['unequal_offsets']) for x in extras),
               unmatched_pairs=sum(x['window'][-1] for x in extras),
               unequal_pairs=sum(len(x['unequal_offsets']) for x in extras),
               by_law=dict(by_law), by_language=dict(by_language), counterexamples=extras,
               eye_source_reads=0, solver_runs=0, ignored_bytes=owned_bytes,
               verification_command='~/eyeloop/venv/bin/python -B scripts/ow1765_run.py verify',
               generation_inputs=[result['generated'][label] for label in
                                  ('calibration', 'holdout', 'fresh_packets')])


def gates():
    setup = read(OUT / 'STAGE0.json')
    diagnosis = read(OUT / 'STAGE0_DIAGNOSTIC.json')
    assert setup['status'] == 'FAIL' and diagnosis['unmatched_windows'] > 0
    checkpoint('GATES', status='STOPPED_AT_STAGE0',
               reason='The required trimmed-detector overlap with at least one planted copy fails.',
               stages={'1_freeze': 'gated by stage 0', '2_power': 'no frozen protocol or new draws',
                       '3_tolerance': 'no power results for A', '4_eye': 'no power results for C'},
               arms={'A': 'oracle full', 'B': 'oracle 9/9 trim', 'C': 'detector 9/9 trim'},
               calibration_sizes=[40, 160], menus=[6, 12], pair_results='unmeasured',
               new_calibration=0, new_holdouts=0, eye_source_reads=0, solver_runs=0,
               cpu_through_diagnosis_seconds=round(setup['cpu_seconds'] + diagnosis['cpu_seconds'], 3))


if __name__ == '__main__':
    free_disk()
    environment(WORK / 'cache')
    {'stage0': stage0, 'diagnose': diagnose, 'gates': gates,
     'verify': lambda: stage0(verify_only=True)}[sys.argv[1]]()
