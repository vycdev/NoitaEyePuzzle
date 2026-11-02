#!/usr/bin/env python3
"""Synthetic-only package build, signal/resume pilot and compact receipts."""
import argparse
import ast
import random
import re
import signal
import subprocess
import sys
import time
import urllib.request
from b2_support928 import *

OWNED = ['scripts/b2_support928.py', 'scripts/b2_gate_collect928.py',
         'scripts/b2_eye_a27_longjob.py', 'scripts/b2_package_test928.py',
         'results/b2_eye_job_20261102/EYE_RUN.md', 'results/b2_eye_job_20261102/PINS.json']
EXCLUDED = [11, 84, 98, 2701, 345, 174, 768, 1661, 219, 74, 120, 13662, 13691,
            13593, 13580, 12612, 11295, 13140, 10492, 13173, 13663, 10863,
            1400, 1342, 5186, 11940, 13920, 7000, 76, 36190, 45046,
            10481, 11967, 48387, 60049, 10927, 13850, 13919]


def freeze():
    clock('stage1_before_build_freeze')
    verify_package(False)
    for name in OWNED:
        if name.endswith('.py'):
            ast.parse((ROOT / name).read_text(), filename=name)
    write(R / 'BUILD_FREEZE.json', dict(utc=now(), files={name: sha(ROOT / name) for name in OWNED},
          protocol_preplant_commit='3011bef4', first_pilot_not_built=not (G / 'pilot_parent.json').exists()))
    clock('stage1_build_freeze_complete', files=len(OWNED))


def generate(seed):
    clock('stage2_before_pilot_build', seed=seed)
    start = time.monotonic()
    provision()
    e = engine()
    import filler917
    import numpy as np
    assert 35 not in EXCLUDED
    raw_path = G / 'pg35.txt'
    if not raw_path.exists():
        with urllib.request.urlopen('https://www.gutenberg.org/cache/epub/35/pg35.txt', timeout=60) as response:
            raw_path.write_bytes(response.read())
    raw = raw_path.read_text(encoding='utf-8-sig')
    body = re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n', raw, maxsplit=1)[-1]
    body = re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK', body, maxsplit=1)[0]
    text = ' '.join(re.sub('[^a-z]+', ' ', body.lower()).split())
    (G / 'text35.txt').write_text(text)
    book = filler917.Book.__new__(filler917.Book)
    book.bid, book.A, book.text = 35, 27, text
    book.seq = np.asarray(['abcdefghijklmnopqrstuvwxyz '.index(c) for c in text], np.int32)
    book.starts = np.asarray([m.start() for m in re.finditer(r'(?<!\S)\S', text)], np.int64)
    book.cache = {}
    filler917.BOOKCACHE[35] = book
    plant = filler917.natural(27, 35, seed)
    key = e.ENC.key(random.Random(seed + 1), 27)
    cipher = e.ENC.encode(plant['plaintext'], **key)
    write(G / 'pilot_parent.json', dict(A=27, ciphertext=cipher, supplied=key['w'][:2]))
    write(G / 'pilot_truth.json', dict(key=key, **plant))
    write(R / 'PILOT_SOURCE.json', dict(book=35, title='The Time Machine', author='H. G. Wells', seed=seed,
          url='https://www.gutenberg.org/cache/epub/35/pg35.txt', raw_sha256=sha(raw_path),
          normalized_sha256=sha(G / 'text35.txt'), normalized_characters=len(text),
          disjoint_exclusion_ids=EXCLUDED, disjoint_from_steps=[917, 918, 919, 922, 923, 925],
          parent_sha256=sha(G / 'pilot_parent.json'), truth_sha256=sha(G / 'pilot_truth.json'),
          protocol_sha256=sha(R / 'EYE_RUN.md'), build_freeze_sha256=sha(R / 'BUILD_FREEZE.json'),
          protocol_committed_before_generation=True, utc=now()))
    charge('build_and_synthetic_generation', time.monotonic() - start)
    clock('stage2_pilot_build_complete', seconds=time.monotonic() - start)


def pilot():
    clock('stage2_before_pilot_search')
    start = time.monotonic()
    base = G / 'pilot_run'
    assert not base.exists(), 'Use a fresh output after an exposed failed control.'
    command = [sys.executable, str(ROOT / 'scripts/b2_eye_a27_longjob.py'), '--resume',
               '--stand-in', str(G / 'pilot_parent.json'), '--pilot-supplied', '--output', str(base)]
    env = dict(os.environ, LONGJOB_WORKERS='1')
    with (G / 'pilot_first.log').open('w') as log:
        proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
        signaled = False
        observed = None
        try:
            deadline = time.monotonic() + 300
            while proc.poll() is None:
                pp = base / 'PROGRESS.json'
                if pp.exists():
                    p = read(pp)
                    if p.get('event') == 'CHUNK_STARTED' and p.get('current_case') == 'NULL0':
                        observed = p
                        proc.send_signal(signal.SIGTERM)  # Our own coordinator only.
                        signaled = True
                        break
                assert time.monotonic() < deadline, 'PILOT_SIGNAL_TEST_TIMEOUT'
                time.sleep(.1)
            proc.wait(timeout=150)
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=1300)
    assert proc.returncode == 0 and signaled, ('PILOT_PRE_RESUME_CRASH', proc.returncode, signaled)
    state = read(base / 'PROGRESS.json')
    assert state['event'] == 'STOPPED_CHECKPOINT'
    finished = {}
    # Exact task-owned allowlist, not a broad result/truth search.
    for case in ('EYE', 'NULL0', 'NULL1', 'NULL2', 'NULL3'):
        path = base / 'chunks' / case / '0000.json'
        if path.exists():
            finished[str(path.relative_to(base))] = dict(sha256=sha(path), mtime_ns=path.stat().st_mtime_ns)
    assert finished and len(finished) < 5
    with (G / 'pilot_resume.log').open('w') as log:
        completed = subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=900)
    assert completed.returncode == 0
    for name, receipt in finished.items():
        path = base / name
        assert dict(sha256=sha(path), mtime_ns=path.stat().st_mtime_ns) == receipt
    result = read(base / 'RESULT.json')
    assert result['label'] == 'EYE_CANDIDATE' and result['nulls_empty'] == 4 and result['eye_accepted'] == 1
    # Output + seal checked BEFORE opening this pilot's truth.
    output = base / 'outputs/EYE.json'
    assert sha(output) == read(output.with_suffix('.seal.json'))['output_sha256']
    truth = read(G / 'pilot_truth.json')
    best = result['outputs'][0]['best']
    from b2_gate_collect928 import physical, Readability, check_best
    parent = read(G / 'pilot_parent.json')['ciphertext']
    assert best['plaintext'] == truth['plaintext'] and best['key'] == truth['key']
    assert physical(best['plaintext'], best['key']) == parent
    check_best(best, parent, Readability(MIRROR), 'pilot')
    cert = read(base / 'NULL_CERTIFICATION.json')
    assert cert['passed'] and len(cert['rows']) == 4
    last = read(base / 'PROGRESS.json')['session_history'][-1]
    assert last['resumed_chunks'] == len(finished) and last['new_chunks'] == 5 - len(finished)
    receipt = dict(label='PILOT_PASS', exact_characters=1027, recovered_key_exact=True, reencrypt=True,
                   nulls_certified=4, nulls_rejected=4, full_key_gate_credit=False, workers=1,
                   signal='SIGTERM to own coordinator during NULL0 chunk', signal_observation=observed,
                   finished_before_resume=finished, finished_chunks_unchanged=True, resumed_chunks=last['resumed_chunks'],
                   new_chunks=last['new_chunks'], result_sha256=sha(base / 'RESULT.json'),
                   manifest_sha256=sha(base / 'MANIFEST.json'), certification_sha256=sha(base / 'NULL_CERTIFICATION.json'),
                   protocol_sha256=sha(R / 'EYE_RUN.md'), build_freeze_sha256=sha(R / 'BUILD_FREEZE.json'),
                   seconds=time.monotonic() - start, utc=now())
    write(R / 'PILOT.json', receipt)
    charge('pilot_search_signal_resume_and_regrade', time.monotonic() - start)
    clock('stage2_pilot_complete', exact_characters=1027, nulls_empty=4, reused=last['resumed_chunks'])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=['freeze', 'generate', 'pilot'])
    p.add_argument('--seed', type=int, default=928100000)
    args = p.parse_args()
    if args.stage == 'freeze':
        freeze()
    elif args.stage == 'generate':
        generate(args.seed)
    else:
        pilot()


if __name__ == '__main__':
    main()
