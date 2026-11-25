"""Verify the pilot receipt or regenerate its synthetic files in an ignored directory."""

import math
import subprocess
import sys
from unittest.mock import patch

import sq1764_run as run
from ft1578_runtime import ROOT, awake, environment, free_disk, read, utc, verify, write


def verify_protocol():
    result = read(run.OUT / 'STAGE2.json')
    path = run.OUT / 'PROTOCOL.json'
    commit = result['protocol_commit']
    free_disk()
    blob = subprocess.check_output(['git', 'show', f'{commit}:{path.relative_to(ROOT)}'],
                                   cwd=ROOT, timeout=30)
    assert blob == path.read_bytes()
    protocol = read(path)
    for spec in [protocol['deadline_start'], protocol['setup'], *protocol['dependencies']]:
        verify(spec)
    return result, protocol, commit


def audit(result, protocol):
    from fm1577_common import encrypt

    generated = result['generated']
    for spec in generated.values():
        verify(spec)
    holdout = read(ROOT / generated['holdout']['path'])
    packets = read(ROOT / generated['fresh_packets']['path'])
    for row, stored in zip(holdout, packets, strict=True):
        packet, key = stored['packet'], stored['key']
        assert stored['tag'] == row['tag']
        assert encrypt(key['plaintext'], key['q'], key['T'], packet['sites']) == packet['ciphertext']
    calls = 0
    powered = []
    for trial in result['trials']:
        first, second = trial['pair']
        passes = True
        for lang, pair_result in trial['languages'].items():
            model = pair_result['model']
            for law, actual in pair_result['laws'].items():
                matching = [row for row in holdout if (row['language'], row['law']) == (lang, law)]
                expected = []
                for row, margin in zip(matching, actual['margins'], strict=True):
                    terms = [(row['stats'][name] - midpoint) * weight for name, midpoint, weight in
                             zip(protocol['feature_order'], model['midpoint'], model['weight'], strict=True)]
                    score = math.fsum(terms)
                    assert math.isclose(score, margin, rel_tol=1e-12, abs_tol=1e-12)
                    expected.append(first if score < -1e-12 else second if score > 1e-12 else None)
                assert expected == actual['calls'] and len(expected) == 10
                correct = expected.count(law)
                wrong = len(expected) - correct - expected.count(None)
                assert (correct, wrong) == (actual['correct'], actual['wrong'])
                passes &= correct >= 8 and wrong <= 2
                calls += len(expected)
        assert trial['powered'] == passes
        if passes:
            powered.append(trial['pair'])
    assert powered == result['powered']
    return dict(fresh_packets_replayed=len(packets), held_out_pair_calls_recounted=calls)


def regenerate(result, protocol, commit):
    dest = run.WORK / 'regenerated'
    dest.mkdir()
    (dest / 'checkpoints').mkdir()
    out = dest / 'checkpoints'
    write(out / 'START.json', dict(utc=utc(), start_awake=awake(), hard_awake_seconds=9000))
    with patch.multiple(run, WORK=dest, OUT=out, pushed_protocol=lambda: (protocol, commit)):
        run.stage2()
    replay = read(out / 'STAGE2.json')
    for label, saved in result['generated'].items():
        verify(saved, ROOT / replay['generated'][label]['path'])
    assert replay['trials'] == result['trials']
    print('PASS: all three regenerated synthetic files and the pair results match.')


if __name__ == '__main__':
    environment(run.WORK / 'cache')
    result, protocol, commit = verify_protocol()
    if sys.argv[1:] == ['--regenerate']:
        regenerate(result, protocol, commit)
    elif not sys.argv[1:]:
        evidence = audit(result, protocol)
        owned = sum(path.stat().st_size for path in run.WORK.rglob('*') if path.is_file())
        stages = ['STAGE0', 'PROTOCOL', 'STAGE2', 'STAGE3']
        cpu_seconds = {name: read(run.OUT / f'{name}.json')['cpu_seconds'] for name in stages}
        cpu_seconds.update(preliminary_archived_audit=2.80, receipt_audit=round(run.cpu(), 3))
        run.record('RETENTION', status='PASS', **evidence, generated=result['generated'],
                   owned_bytes=owned, deleted_bytes=0, stage_cpu_seconds=cpu_seconds,
                   experiment_cpu_seconds=round(sum(cpu_seconds.values()), 3),
                   regeneration='python -B scripts/sq1764_replay.py --regenerate',
                   regenerate_requires='Frozen commit inputs and the four local pinned prose editions in the 1761 SOURCES receipt.',
                   eye_source_reads=0)
    else:
        raise SystemExit('Use no arguments to audit, or --regenerate to reproduce synthetic files.')
