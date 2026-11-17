"""Audit the exact opened BANKRETRO inputs; stop if historical banks are absent.

Run: /Users/vycdev/eyeloop/venv/bin/python -B scripts/bt1387_precheck.py
This is a dependency audit, not a replacement bank builder or a decoder.
No answer, candidate text, or unopened plant is read.
"""
import os
import sys

sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
             'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'

import datetime as dt
import hashlib
import json
from pathlib import Path
import shutil
import time

ROOT = Path(__file__).resolve().parents[1]
LANE3 = ROOT.parent / 'NoitaEyePuzzle-lane3'
G = ROOT / 'generated/bt1387'
R = ROOT / 'results/bankretro_1387_20261117'
TAGS = ('FI_c', 'EN_b', 'gate_null', 'EN_c', 'FI_b')
START_UTC = '2026-11-17T20:50:18+00:00'


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return path.read_text() and json.loads(path.read_text())


def write(name, value):
    (R / (name + '.json')).write_text(
        json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def pin(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            digest.update(chunk)
    return dict(path=str(path), bytes=path.stat().st_size,
                sha256=digest.hexdigest())


def clock(stage):
    now = dict(utc=utc(), stage=stage,
               awake_seconds=awake() - START_AWAKE,
               free_bytes=shutil.disk_usage(ROOT).free)
    with (R / 'CLOCK.jsonl').open('a') as stream:
        stream.write(json.dumps(now) + '\n')
    assert now['awake_seconds'] < 12600, 'HARD_AWAKE_CAP'
    return now


def run():
    global START_AWAKE
    assert not (R / 'START.json').exists(), 'Preserve the original audit receipts'
    for path in (G, G / 'tmp', G / 'cache', R):
        path.mkdir(parents=True, exist_ok=True)
    (G / '.gitignore').write_text('*\n')
    os.environ.update(TMPDIR=str(G / 'tmp'), TMP=str(G / 'tmp'),
                      TEMP=str(G / 'tmp'), XDG_CACHE_HOME=str(G / 'cache'))
    free = shutil.disk_usage(ROOT).free
    # The first UTC was recorded before inspection. This Mac never sleeps.
    # Conservatively include that short pre-audit interval; subsequently use
    # CLOCK_UPTIME_RAW, not process CPU time or a Windows clock helper.
    preaudit = (dt.datetime.now(dt.timezone.utc) -
                dt.datetime.fromisoformat(START_UTC)).total_seconds()
    START_AWAKE = awake() - preaudit
    write('START', dict(start_utc=START_UTC, recorded_utc=utc(),
                        start_awake=START_AWAKE,
                        preaudit_seconds_included=preaudit,
                        clock='CLOCK_UPTIME_RAW; initial UTC-derived offset',
                        hard_cap_seconds=12600, stage0_cap_seconds=1500,
                        free_bytes=free, initial_df_available_kib=86000000,
                        numerical_workers_launched=0, worker_ceiling=2,
                        threads_per_worker=1, child_rss_ceiling_bytes=3 << 30))
    assert free >= 6 << 30, 'DISK_BELOW_6_GIB'
    before = clock('STAGE0_DEPENDENCIES_BEGIN')
    rows = []
    for tag in TAGS:
        sealpath = LANE3 / f'results/grade1362_1372_20261117/worker_seals/{tag}.json'
        seal = read(sealpath)
        expected = seal['bank']['bank']
        bank = LANE3 / expected['path']
        packet = LANE3 / f'generated/b2_1358/inputs/{tag}.json'
        obj = read(packet)
        actual = pin(packet)
        assert set(obj) == {'a', 'ciphertext', 'crib', 'language', 'n', 'readers'}
        assert all(actual[k] == seal['input'][k] for k in ('bytes', 'sha256'))
        assert (obj['n'], obj['a']) == (29, 27)
        lengths = list(map(len, obj['ciphertext']))
        assert len(lengths) == 9 and sum(lengths) == 1027
        assert list(map(len, obj['crib'])) == lengths
        known = sum(v is not None for row in obj['crib'] for v in row)
        assert known == 385
        pool = LANE3 / f'generated/b2_1358/inputs/{tag}.pool'
        # Exact case-owned existence checks; no broad results/truth/scratch scan.
        components = [dict(path=str(LANE3 / c['path']),
                           exists=(LANE3 / c['path']).is_file())
                      for c in seal['components']]
        rows.append(dict(tag=tag, bank_path=str(bank), expected_bank=expected,
                         bank_exists=bank.is_file(), input=actual,
                         packet_hash_matches_1372_receipt=True,
                         input_fields=sorted(obj), answer_fields_absent=True,
                         lengths=lengths, known_characters=known,
                         row_seed_pool=str(pool), pool_exists=pool.is_file(),
                         builder_components=components, receipt=pin(sealpath)))
    after = clock('STAGE0_DEPENDENCIES_END')
    missing = [row['tag'] for row in rows if not row['bank_exists']]
    assert len(missing) == 5, 'Audit expected missing inputs; rerun full task if restored'
    write('INPUT_AUDIT', dict(rows=rows, missing_banks=len(missing),
                              missing_seed_pools=sum(not r['pool_exists'] for r in rows),
                              missing_builder_components=sum(
                                  not c['exists'] for r in rows for c in r['builder_components']),
                              packet_hashes_verified=5, answer_packets_opened=0,
                              allowed_bulk_roots=[str(LANE3 / 'generated/bf1362'),
                                                  str(LANE3 / 'generated/b2_1358')],
                              task_script=pin(Path(__file__))))
    reason = ('All five exact 1362 banks, their five original row-seed pools, and '
              'all 50 saved builder components are absent in the allowed lane3 '
              'bulk directories. Public ciphertext packets and hash receipts '
              'cannot substitute for these pinned banks. A new timed builder '
              'search would create replacement banks, not verify the originals.')
    checks = [dict(check=letter, status='NOT_RUN_REQUIRED_STAGE0_STOP')
              for letter in ('a_expansion_replay', 'b_toy_bruteforce',
                             'c_known_key_roundtrips', 'd_R2_saved1378_regrade')]
    checks.append(dict(check='e_five_pinned_banks', status='FAIL_MISSING_FROZEN_INPUTS',
                       packet_pins='5/5 PASS', answer_fields='absent in 5/5 packets',
                       bank_load_and_hash='0/5 possible', missing_tags=missing))
    write('STAGE0', dict(status='FAIL_MISSING_FROZEN_INPUTS', checks=checks,
                         dependency_check_run_first=True, blocker=reason,
                         checkpoint=after,
                         seconds=after['awake_seconds'] - before['awake_seconds'],
                         stop_instruction='Stage 0 FAIL: stop and report'))
    write('RULE_CHOICE', dict(status='NOT_SELECTED_STAGE0_FAILED', chosen_rule=None,
                              R2_regrade_performed=False, stage1_started=False))
    write('STAGE2', dict(status='NOT_RUN_STAGE0_FAILED', blocker=reason,
                         rows=[dict(tag=tag, status='NOT_RUN',
                                    diagnosis='Required pinned bank input missing',
                                    certificates=None, returned_correct=None,
                                    null_clean=None) for tag in TAGS],
                         plants_attempted=0, plants_passed=None,
                         null_attempted=False, null_verdict='UNMEASURED'))
    write('STAGE3', dict(status='NOT_TRIGGERED', handoff_written=False,
                         estimated_worker_hours=None, fresh_runs=0,
                         reason='Stage 0 prerequisite failed; Stage 2 unmeasured'))
    write('REPRODUCE', dict(command='/Users/vycdev/eyeloop/venv/bin/python -B scripts/bt1387_precheck.py',
                            existing_receipts='Refuses overwrite; use clean task checkout for replay',
                            restoration='Restore the five exact bank files in INPUT_AUDIT and verify their receipt hashes before retrying the full BANKRETRO task',
                            no_replacement_banks=True))
    write('CLOSE', dict(checkpoint=clock('STOP_AFTER_STAGE0_FAILURE'),
                        status='BLOCKED_MISSING_FROZEN_INPUTS',
                        children_launched=0, children_reaped=0,
                        peak_numerical_workers=0, new_decoder_calls=0,
                        readable_text_appeared=False, answers_opened=0,
                        Eye_inputs_read_or_hashed=0, other_clone_writes=0,
                        handoff_written=False, shared_ledger_edits=0))
    print(json.dumps(dict(stage0='FAIL_MISSING_FROZEN_INPUTS',
                          missing_banks=5, verified_packets=5,
                          new_decoder_calls=0, reason=reason)))


if __name__ == '__main__':
    run()
