#!/usr/bin/env python3
"""Fail-closed and physical-encoder checks on task-owned synthetic copies only."""
import random
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace
from b2_support928 import *


def main():
    clock('stage2_before_guard_controls')
    start = time.monotonic()
    from b2_gate_collect928 import physical, legal, Disagrees
    from b2_eye_a27_longjob import authorize, certify, discover, kernel
    e = engine()
    checks = {}
    rng = random.Random(928400000)
    for index in range(24):
        key = e.ENC.key(rng, 27)
        text = [[rng.randrange(27) for _ in range(n)] for n in L]
        cipher = e.ENC.encode(text, **key)
        assert physical(text, key) == cipher
        assert physical(cipher, key, True) == text
    checks['independent_full_size_physical_roundtrips'] = 24
    checks['physical_characters'] = 24 * 1027
    badkey = dict(A=27, w=[0] * 6, mul=0, off=0)
    try:
        legal(badkey)
        raise RuntimeError('FAILED_CONTROL: illegal key accepted')
    except Disagrees:
        checks['illegal_key_rejected'] = True
    fake = G / 'faults/FAKE_GATE_CERTIFICATE.json'
    write(fake, dict(label='INCOMPLETE', agreement=True))
    try:
        authorize(SimpleNamespace(stand_in=None, gate_certificate=fake, gate_root=JOB))
        raise RuntimeError('FAILED_CONTROL: partial gate authorized')
    except AssertionError:
        checks['partial_gate_rejected_before_eye_access'] = True
    parent = read(G / 'pilot_parent.json')['ciphertext']
    cert = read(G / 'pilot_run/NULL_CERTIFICATION.json')
    packet = read(G / 'pilot_run' / cert['rows'][0]['null_packet'])
    packet['ciphertext'][0][0] = (packet['ciphertext'][0][0] + 1) % 83
    try:
        certify(parent, packet, discover(e, kernel(e), parent))
        raise RuntimeError('FAILED_CONTROL: mutated null certified')
    except AssertionError:
        checks['mutated_null_rejected'] = True
    damaged = G / 'faults/damaged_chunk_run'
    shutil.copytree(G / 'pilot_run', damaged)
    cp = damaged / 'chunks/EYE/0000.json'
    value = read(cp)
    value['tested_words'] += 1
    write(cp, value)
    command = [sys.executable, '-B', str(ROOT / 'scripts/b2_eye_a27_longjob.py'), '--resume',
               '--stand-in', str(G / 'pilot_parent.json'), '--pilot-supplied', '--output', str(damaged)]
    with (G / 'faults/damaged_chunk.log').open('w') as log:
        run = subprocess.run(command, env=dict(os.environ, LONGJOB_WORKERS='1'), stdout=log,
                             stderr=subprocess.STDOUT, timeout=120)
    assert run.returncode != 0 and read(damaged / 'RESULT.json')['label'] == 'INCOMPLETE'
    assert read(damaged / 'PROGRESS.json')['session_history'][-1]['new_chunks'] == 0
    checks['tampered_sealed_chunk_fails_closed_before_search'] = True
    checks['stale_candidate_result_invalidated_on_error'] = True
    unsealed = G / 'faults/unsealed_output_run'
    shutil.copytree(G / 'pilot_run', unsealed)
    missing = unsealed / 'outputs/EYE.seal.json'
    missing.unlink()
    before = {case: sha(unsealed / f'chunks/{case}/0000.json') for case in ('EYE', 'NULL0', 'NULL1', 'NULL2', 'NULL3')}
    command[-1] = str(unsealed)
    with (G / 'faults/unsealed_output.log').open('w') as log:
        run = subprocess.run(command, env=dict(os.environ, LONGJOB_WORKERS='1'), stdout=log,
                             stderr=subprocess.STDOUT, timeout=120)
    assert run.returncode == 0 and read(unsealed / 'RESULT.json')['label'] == 'EYE_CANDIDATE'
    session = read(unsealed / 'PROGRESS.json')['session_history'][-1]
    assert session['new_chunks'] == 0 and session['resumed_chunks'] == 5
    for case, expected in before.items():
        assert sha(unsealed / f'chunks/{case}/0000.json') == expected
    checks['unsealed_output_rebuilt_with_zero_repeated_chunks'] = True
    write(R / 'GUARD_CONTROLS.json', dict(passed=True, checks=checks, seed=928400000,
          seconds=time.monotonic() - start, utc=now(), build_freeze_sha256=sha(R / 'BUILD_FREEZE.json')))
    charge('guard_controls_and_independent_encoder', time.monotonic() - start)
    clock('stage2_guard_controls_complete', passed=True, **checks)


if __name__ == '__main__':
    main()
