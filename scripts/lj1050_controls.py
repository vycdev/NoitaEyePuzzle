"""Authenticated historical puzzle replays and actual kill/resume controls.

This never submits a job and never executes a new Eye menu call. The frozen
DETREPLAY1050 timing-blind rule governs admission; raw hashes remain reported.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import collections
import json
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path

from lj1050_common import ROOT, OUT, sha, read, write, utc, status
from lj1050_tt1015 import parse_packet, validate_packet, semantic_output, digest
from lj1050_canonical import canonical_sha256, split, parse_raw
LANE1 = Path('/Users/vycdev/code/NoitaEyePuzzle')
R15 = Path('results/tolerant_windows_1015_20261104')
BASE = OUT/'generated'

PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'


def copy_verified(rel, expected):
    src, dst = LANE1/rel, ROOT/rel
    assert sha(src) == expected, rel
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    assert sha(dst) == expected, rel
    return dst


def prepare():
    old = ROOT/R15/'generated'
    rows = list(map(json.loads, (old/'calls1015.jsonl').read_text().splitlines()))
    positives = [r for r in rows if r['name'].startswith('GATE1015') and r['hits']]
    assert len(positives) == 8
    selected = positives[:]
    for A in (27, 30):
        selected += [r for r in rows if r['name'].startswith(f'GATE1015_A{A}_n')][:4]
        selected += [r for r in rows if r['name'].startswith(f'GATE1015_A{A}_p') and not r['hits']][:2]
        eye = [r for r in rows if r['name'].startswith(f'EYE1015_TT_A{A}_r')]
        selected += [eye[0], eye[-1]]
    assert len(selected) == len({x['name'] for x in selected}) == 24
    spec = dict(mode='COMPLETED1015_REPLAY', calls=[])
    for s in selected:
        ip = R15/'generated/inputs'/(s['name']+'.in')
        op = R15/'generated/outputs'/(s['name']+'.jsonl')
        copy_verified(ip, s['input_sha256']); copy_verified(op, s['output_sha256'])
        spec['calls'].append(dict(source_name=s['name'], input_path=str(ip), output_path=str(op),
                                  input_sha256=s['input_sha256'], output_sha256=s['output_sha256']))
    write(BASE/'controls/REPLAY_LIST.json', spec)
    # A fresh identity of repeated historical gate-null packets; never an Eye packet.
    null = next(x for x in spec['calls'] if '_n' in x['source_name'])
    write(BASE/'controls/RESUME_LIST.json', dict(mode=spec['mode'], calls=[null]*512))
    # A changed cap must be refused before any child is launched.
    raw = (ROOT/null['input_path']).read_text().split()
    raw[4] = '59'
    fault = BASE/'controls/WRONG_CAP.in'
    fault.write_text(' '.join(raw)+'\n')
    bad = dict(null, input_path=str(fault.relative_to(ROOT)), input_sha256=sha(fault))
    write(BASE/'controls/WRONG_CAP_LIST.json', dict(mode=spec['mode'], calls=[bad]))
    answers = []
    for A in (27, 30):
        seal = read(ROOT/R15/f'GATE_INPUT_SEAL1015_{A}.json')
        for a in seal['answers']:
            copy_verified(Path(a['path']), a['sha256'])
            answers.append(a)
    write(OUT/'REPLAY_INPUTS1050.json', dict(utc=utc(), list_sha256=sha(BASE/'controls/REPLAY_LIST.json'),
          calls=[dict(name=s['name'], A=s['A'], status=s['status'], hits=s['hits'],
                      input_sha256=s['input_sha256'], output_sha256=s['output_sha256']) for s in selected],
          answers=answers, gate_positive_calls=8, gate_negative_calls=12, already_run_eye_calls=4,
          new_eye_calls=0, scratch_list_calls=512, scratch_uses_only_gate_null=True))

    # Independently authenticate the already-completed800 null calls. Keep only
    # compact hashes locally; the pinned historical seals remain authoritative.
    nulljobs = read(old/'EYE_NULL_JOBS1015.json')
    calls = {r['name']: r for r in rows}
    seals = {r['name']: r['sha256'] for r in read(ROOT/R15/'EYE_NULL_OUTPUT_SEAL1015.json')['outputs']}
    receipts = []
    for j in nulljobs:
        s = calls[j['name']]
        ip = LANE1/R15/'generated/inputs'/(j['name']+'.in')
        op = LANE1/R15/'generated/outputs'/(j['name']+'.jsonl')
        assert sha(ip) == s['input_sha256'] and sha(op) == s['output_sha256'] == seals[j['name']]
        p = validate_packet(ip.read_text(), j['A'])
        assert p['ct'] == j['ct'] and p['crib'] == j['crib']
        rawout = [json.loads(x) for x in op.read_text().splitlines()]
        assert not any('q' in x for x in rawout)
        assert rawout[-1]['status'] == s['status'] == 'EMPTY' and rawout[-1]['exhaustive'] and s['exhaustive']
        assert rawout[-1]['hits'] == s['hits'] == 0
        receipts.append(dict(name=j['name'], A=j['A'], input_sha256=s['input_sha256'],
                             output_sha256=s['output_sha256'], status='EMPTY', exhaustive=True, hits=0))
    assert len(receipts) == len({r['name'] for r in receipts}) == 800
    write(OUT/'HISTORICAL_NULLS1050.json', dict(utc=utc(), status='PASS', calls=800,
          per_alphabet=dict(collections.Counter(str(r['A']) for r in receipts)),
          four_certified_parents_per_alphabet=True, all_raw_input_and_output_hashes_checked=True,
          all_packets_equal_pinned_null_jobs=True, all_exhaustive_empty=True, new_calls=0, receipts=receipts))
    print('Prepared24 historical replays,512 gate-null resume calls,800 authenticated historical nulls', flush=True)


def command(listname, work):
    return [PYTHON, '-B', 'scripts/lj1050_tt1015.py', '--resume', '--replay-list',
            str(BASE/'controls'/listname), '--workdir', str(BASE/'controls'/work)]


def run(cmd, log):
    env = dict(os.environ, LONGJOB_WORKERS='1', PYTHONDONTWRITEBYTECODE='1')
    with (BASE/'controls'/log).open('w') as out:
        return subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=out, stderr=subprocess.STDOUT)


def collect_replays():
    p = run(command('REPLAY_LIST.json', 'replays'), 'replays.log')
    assert p.wait() == 0
    w = BASE/'controls/replays'
    rows = [read(q) for q in sorted((w/'calls').glob('*.json'))]
    assert len(rows) == 24
    timing_rows = []
    for row in rows:
        original_path = ROOT/R15/'generated/outputs'/(row['source_name']+'.jsonl')
        original = parse_raw(original_path.read_text())
        rerun = parse_raw((w/row['output_path']).read_text())
        assert canonical_sha256(original) == digest(semantic_output(original))
        assert canonical_sha256(rerun) == row['semantic_output_sha256']
        timing_rows.append(dict(name=row['source_name'], original=split(original)[1], replay=split(rerun)[1]))
    write(BASE/'REMOVED_TIMINGS1050.json', timing_rows)
    answerkeys = {(tuple(a['w']), tuple(a['q'])) for a in
                  (read(ROOT/x['path']) for x in read(OUT/'REPLAY_INPUTS1050.json')['answers'])}
    exact_plant = sum((tuple(h['w']), tuple(h['q'])) in answerkeys for r in rows for h in r['emitted'])
    empty_null = sum('_n' in r['source_name'] and r['status'] == 'EMPTY' and not r['hits'] for r in rows)
    comparisons = [dict(name=r['source_name'], historical_output_sha256=r['reference_output_sha256'],
                        replay_output_sha256=r['output_sha256'], **r['replay_comparison']) for r in rows]
    checks = {k: sum(r[k] for r in comparisons) for k in
              ('status_match', 'exhaustive_match', 'keys_and_text_match', 'semantic_output_hash_match', 'raw_output_hash_match')}
    result = dict(utc=utc(), calls=len(rows), comparisons=checks, details=comparisons,
                  planted_key_returns=exact_plant, exhaustive_empty_gate_nulls=empty_null,
                  all_emitted_keys_independently_reencrypted=True,
                  characters=sum(h['characters'] for r in rows for h in r['emitted']),
                  canonical_hash_control_passed=checks['semantic_output_hash_match'] == len(rows),
                  diagnostic='DETREPLAY1050 removes only top-level seconds and joint_seconds; all other fields compare exactly')
    result['removed_timings'] = dict(path=str((BASE/'REMOVED_TIMINGS1050.json').relative_to(ROOT)), sha256=sha(BASE/'REMOVED_TIMINGS1050.json'), rows=sum(len(t['original'])+len(t['replay']) for t in timing_rows))
    write(OUT/'REPLAY_CONTROLS1050.json', result)
    print(json.dumps(dict(replay_calls=24, comparisons=checks, planted_key_returns=exact_plant)), flush=True)
    return result


def fault():
    p = run(command('WRONG_CAP_LIST.json', 'wrong_cap'), 'wrong_cap.log')
    rc = p.wait()
    log = (BASE/'controls/wrong_cap.log').read_text()
    started = len(list((BASE/'controls/wrong_cap/attempts').glob('*.start.json')))
    passed = rc != 0 and 'REFUSED1045' in log and started == 0
    # Separate direct parsing pins the refusal specifically to the wrong cap.
    try:
        validate_packet((BASE/'controls/WRONG_CAP.in').read_text(), 27)
        direct = False
    except ValueError as e:
        direct = 'cap/solver/e/orthography' in str(e)
    result = dict(utc=utc(), passed=passed and direct, returncode=rc, started_calls=started,
                  wrong_cap=59, required_cap=60, packet_validator_refused_wrong_cap=direct,
                  log_sha256=sha(BASE/'controls/wrong_cap.log'))
    write(OUT/'FAULT_CONTROL1050.json', result)
    print('wrong-cap start refusal', result['passed'], flush=True)
    return result


def resume_test(seconds):
    w = BASE/'controls/interrupted'
    p = run(command('RESUME_LIST.json', 'interrupted'), 'interrupted.log')
    begin = time.monotonic()
    # Blocking wait with a timeout, no numerical controller polling loop.
    try:
        p.wait(timeout=seconds)
        raise RuntimeError('Scratch list finished before the requested kill control')
    except subprocess.TimeoutExpired:
        pass
    before = {q.stem: read(q) for q in (w/'calls').glob('*.json')}
    launched_before = {i: len(list((w/'attempts').glob(f'{i}_*.start.json'))) for i in before}
    p.send_signal(signal.SIGTERM)
    rc = p.wait(timeout=30)
    stop = read(w/'RESULT.json')
    assert stop['status'] == 'CHECKPOINTED_STOP' and 0 < len(before) < 512
    checkpointed = {q.stem: read(q) for q in (w/'calls').glob('*.json')}
    stopped_counts = {i: len(list((w/'attempts').glob(f'{i}_*.start.json'))) for i in checkpointed}
    p = run(command('RESUME_LIST.json', 'interrupted'), 'resumed.log')
    assert p.wait() == 0
    resumed = read(w/'RESULT.json')
    repeats = [i for i, n in stopped_counts.items()
               if len(list((w/'attempts').glob(f'{i}_*.start.json'))) != n]
    assert not repeats
    p = run(command('RESUME_LIST.json', 'uninterrupted'), 'uninterrupted.log')
    assert p.wait() == 0
    reference = read(BASE/'controls/uninterrupted/RESULT.json')
    passed = resumed['done'] == reference['done'] == 512 and resumed['remaining'] == reference['remaining'] == 0
    passed &= resumed['final_state_sha256'] == reference['final_state_sha256'] and not repeats
    result = dict(utc=utc(), passed=passed, interrupted_after_seconds=seconds,
                  total_control_wall_seconds=time.monotonic()-begin, signal='SIGTERM to own replay controller',
                  stopped_returncode=rc, completed_before_signal=len(before), checkpointed_at_stop=len(checkpointed),
                  no_completed_call_repeats=len(repeats) == 0, repeated_completed_calls=repeats,
                  completed_before_signal_launch_counts=launched_before,
                  calls_per_final_run=512, resumed_done=resumed['done'], uninterrupted_done=reference['done'],
                  resumed_final_state_sha256=resumed['final_state_sha256'],
                  uninterrupted_final_state_sha256=reference['final_state_sha256'],
                  final_state_excludes_measured_timings=True,
                  all_scratch_calls_are_completed_historical_gate_null_replays=True)
    write(OUT/'KILL_RESUME1050.json', result)
    print(json.dumps({k: result[k] for k in ('passed', 'completed_before_signal', 'no_completed_call_repeats')}), flush=True)
    return result


def finish():
    replay = read(OUT/'REPLAY_CONTROLS1050.json')
    restart = read(OUT/'KILL_RESUME1050.json')
    f = read(OUT/'FAULT_CONTROL1050.json')
    passed = (replay['canonical_hash_control_passed'] and restart['passed'] and f['passed'] and
              replay['planted_key_returns'] == 8 and replay['exhaustive_empty_gate_nulls'] == 8 and replay['calls'] == 24 and
              all(v == replay['calls'] for k, v in replay['comparisons'].items() if k != 'raw_output_hash_match') and
              read(OUT/'CANON_FAULTS1050.json')['passed'] and read(OUT/'MENU_REFUSAL1050.json')['passed'])
    write(OUT/'RUNNER_CONTROLS1050.json', dict(utc=utc(), status='PASS' if passed else 'FAILED_CONTROL',
          request_allowed=passed, replay_calls=replay['calls'], replay_comparisons=replay['comparisons'],
          planted_key_returns=replay['planted_key_returns'], null_returns_nothing=replay['exhaustive_empty_gate_nulls'],
          kill_resume_passed=restart['passed'], planted_fault_refused=f['passed'],
          explanation='A frozen timing-blind replay or other required control failed. No request may be written.'
          if not passed else 'All required controls passed.',
          runner_sha256=sha(ROOT/'scripts/lj1050_tt1015.py'),
          receipts={str(p.relative_to(ROOT)): sha(p) for p in [OUT/q for q in
                    ('DETREPLAY1050.json','CANON_FAULTS1050.json','MENU_REFUSAL1050.json',
                     'REPLAY_INPUTS1050.json','REPLAY_CONTROLS1050.json','KILL_RESUME1050.json',
                     'FAULT_CONTROL1050.json','HISTORICAL_NULLS1050.json')] +
                    [ROOT/'results/longjob_handover_1045_20261105/HISTORICAL_NULLS1045.json',
                     ROOT/'scripts/lj1050_canonical.py']}))
    status('stage1_checkpoint')
    print('RUNNER_CONTROLS1050', 'PASS' if passed else 'FAILED_CONTROL', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('stage', choices=['prepare', 'replay', 'fault', 'resume', 'finish'])
    ap.add_argument('--seconds', type=float, default=180)
    args = ap.parse_args()
    {'prepare': prepare, 'replay': collect_replays, 'fault': fault,
     'resume': lambda: resume_test(args.seconds), 'finish': finish}[args.stage]()
