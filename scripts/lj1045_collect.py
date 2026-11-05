"""Certify the terminal964 puzzle journal without writing into its job copy.

Uses the frozen external collector's result, independently recounts every
completion and exact origin partition, and preserves honestly bounded costs
where the old coordinator recorded only a global interruption timer.
"""
import sys
sys.dont_write_bytecode = True
import collections
import datetime
import hashlib
import json
import math
import re
import shutil
from fractions import Fraction
from pathlib import Path
from lj1045_prepare import ROOT, OUT, read, write, sha, utc, status

JOB = Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-joint_long_964_20261103')
D = JOB/'results/joint_long_964_20261103'
G = D/'generated'
SNAP = OUT/'generated/collected964'
ADAPTER = ROOT/'results/joint_long_964_20261103/generated/COLLECTED_SLOT1045.json'


def dig(o):
    return hashlib.sha256(json.dumps(o, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def main():
    clock = utc()
    stext = status('stage2_certification_before')
    assert 'joint_long_964_20261103 expired' in stext, 'Only the pinned terminal964job is admitted'
    current = read(Path('/Users/vycdev/eyeloop/longjob/current.json'))
    assert Path(current['clone']) == JOB and current['name'] == 'joint_long_964_20261103'
    SNAP.mkdir(parents=True, exist_ok=True)
    sources = [G/'STATE.json', G/'PROGRESS.json', G/'RESULT.json', D/'CODE_FREEZE.json',
               D/'INPUTS.json', D/'JOINT_LONG_PROTOCOL.json',
               Path('/Users/vycdev/eyeloop/longjob/current.json'),
               Path('/Users/vycdev/eyeloop/longjob/job.log'), ADAPTER]
    before = {str(p): sha(p) for p in sources}
    freeze = read(D/'CODE_FREEZE.json')
    filepins = []
    for rel, expected in list(freeze['files'].items())+list(freeze['answers'].items()):
        assert sha(JOB/rel) == expected, rel
        filepins.append(dict(path=str(JOB/rel), sha256=expected))
    assert sha(D/'INPUTS.json') == freeze['inputs_sha256']
    assert sha(D/'JOINT_LONG_PROTOCOL.json') == freeze['protocol_sha256']
    result, state, progress = read(G/'RESULT.json'), read(G/'STATE.json'), read(G/'PROGRESS.json')
    assert not result['complete'] and result['label'] == 'CHECKPOINTED_STOP'
    assert result['progress'] == progress and progress['workers'] == 0
    assert all(not a['active'] for a in state['arms'].values())
    certified = read(ADAPTER)
    assert certified['passed'] and certified['keys'] == 0
    inputs = read(D/'INPUTS.json')['arms']
    armspec = {a['id']: a for a in inputs}
    for a in inputs:
        assert sha(JOB/a['input']) == a['input_sha256']
    records = {p.stem: read(p) for p in sorted((G/'completed').glob('*.json'))}
    assert len(records) == certified['cubes'] == 302
    assert set(records) == {cid for a in state['arms'].values() for cid in a['done']}
    manifest = []
    for cid, r in records.items():
        assert cid == r['id'] == dig(dict(arm=r['arm'], packet=armspec[r['arm']]['input_sha256'], cube=r['cube']))
        ip, op = JOB/r['input'], JOB/r['output']
        assert sha(ip) == r['input_sha256'] and sha(op) == r['output_sha256']
        p, z = read(ip), read(op)
        assert p['cube'] == z['cube'] == r['cube']
        assert r['grade']['status'] == z['status'] and not z.get('key') and not z.get('plaintext')
        assert r['cube']['depth'] == 0 and r['cube']['path'] == []
        seal = G/'seals'/(cid+'.json')
        if not seal.exists():
            seal = ip.parent.parent/'seals'/(cid+'.json')
        assert read(seal) == {k: v for k, v in r.items() if k != 'grade'}
        for path in (ip, op, seal, G/'completed'/(cid+'.json')):
            manifest.append(dict(path=str(path), bytes=path.stat().st_size, sha256=sha(path)))
    # One scheduler start/end and300new completion lines, with two cached calls.
    logpath = Path('/Users/vycdev/eyeloop/longjob/job.log')
    log = logpath.read_text().splitlines()
    starts = [x for x in log if x.startswith('--- start ')]
    ends = [x for x in log if x.startswith('--- end ')]
    assert len(starts) == len(ends) == 1 and 'state=expired' in ends[0]
    logged = [json.loads(x) for x in log if x.startswith('{')]
    cached = [r for r in records.values() if datetime.datetime.fromisoformat(r['sealed_utc']).timestamp() < current['accepted']]
    new = [r for r in records.values() if r not in cached]
    assert len(cached) == 2 and {r['arm'] for r in cached} == {'K_plant0', 'KL_plant0'}
    assert len(new) == len(logged) == 300
    assert collections.Counter((r['arm'], r['seconds'], r['grade']['status']) for r in new) == collections.Counter(
        (r['arm'], r['seconds'], r['status']) for r in logged)
    assert math.isclose(sum(r['seconds'] for r in cached), 2400.7271470840023, abs_tol=1e-6)
    # Identify final interrupted calls by their authenticated digest, not guesses
    # from arm order. STATE stores only their combined elapsed seconds.
    orphan = []
    for ip in sorted((G/'calls').glob('*.input.json')):
        cid = ip.name.split('.')[0]
        if cid in records:
            continue
        p = read(ip)
        names = [a['id'] for a in inputs if dig(dict(arm=a['id'], packet=a['input_sha256'], cube=p['cube'])) == cid]
        assert len(names) == 1
        name = names[0]
        assert p['cube'] in state['arms'][name]['queue'] and p['cube']['depth'] == 0
        assert not ip.with_name(cid+'.output.json').exists()
        orphan.append(dict(arm=name, id=cid, cube=p['cube'], input_sha256=sha(ip),
                           input_mtime_utc=datetime.datetime.fromtimestamp(ip.stat().st_mtime, datetime.timezone.utc).isoformat()))
    assert len(orphan) == 2 and {x['arm'] for x in orphan} == {'L_plant1', 'NULL_L'}
    interruption = state['interrupted_seconds']
    summary = []
    for spec in inputs:
        name = spec['id']; st = state['arms'][name]
        rr = [r for r in records.values() if r['arm'] == name]
        doneorigins = {r['cube']['origin'] for r in rr}
        assert len(doneorigins) == len(rr) and doneorigins == set(range(len(rr)))
        assert st['status'] == progress['arms'][name]['status'] == 'OPEN'
        statuses = collections.Counter(r['grade']['status'] for r in rr)
        assert set(statuses) <= {'UNKNOWN', 'UNSAT'}
        closed = {r['cube']['origin'] for r in rr if r['grade']['status'] == 'UNSAT'}
        # Independently prove the remaining leaf partition is disjoint and
        # covers precisely the roots not closed UNSAT. All splits reached only
        # depth1; the two interval children still cover their entire parent.
        variable = 'initial0' if spec['partition'] == 'labels' else 'e0_1_0'
        q = st['queue']
        for origin in range(83):
            leaves = [x for x in q if x['origin'] == origin]
            if origin in closed:
                assert not leaves
            elif origin in doneorigins:
                assert len(leaves) == 2
                assert sorted((x['depth'], x['path']) for x in leaves) == [
                    (1, [[variable, 0, 41]]), (1, [[variable, 42, 82]])]
            else:
                assert leaves == [dict(origin=origin, path=[], depth=0)]
        seconds = sum(r['seconds'] for r in rr)
        assert math.isclose(seconds, st['seconds'], abs_tol=1e-7)
        partial = [x for x in orphan if x['arm'] == name]
        bounds = [seconds, seconds+interruption] if partial else [seconds, seconds]
        rootfrac, closedfrac = Fraction(len(rr), 83), Fraction(len(closed), 83)
        total_label = f'{bounds[0]:.3f}–{bounds[1]:.3f}' if partial else f'{seconds:.3f}'
        summary.append(dict(arm=name, status='CAP_UNKNOWN_WITH_UNSAT_ROOTS' if closed else 'CAP_UNKNOWN',
          saved_status=st['status'], completed_cube_calls=len(rr), completed_statuses=dict(statuses),
          completed_root_fraction=str(rootfrac), completed_root_percent=100*float(rootfrac),
          explored_fraction=f'{len(rr)}/83 ({100*float(rootfrac):.5f}%)',
          exhaustively_closed_fraction=str(closedfrac), exhaustively_closed_percent=100*float(closedfrac),
          unresolved_leaf_cubes=len(q), max_attempted_depth=0, max_queued_depth=max(x['depth'] for x in q),
          completed_call_seconds=seconds, total_seconds_with_interruption_overhead=total_label,
          total_seconds_including_interruption_bounds=bounds, interrupted_uncompleted_calls=len(partial),
          cached_call_seconds=sum(r['seconds'] for r in cached if r['arm'] == name),
          exact_per_arm_interruption_seconds_known=not partial))
    completed_seconds = sum(r['seconds'] for r in records.values())
    assert math.isclose(completed_seconds+interruption, progress['machine_seconds'], abs_tol=1e-6)
    assert sum(a['completed_cube_calls'] for a in summary) == 302
    interrupted_names = {x['arm'] for x in orphan}
    combined = sum(a['completed_call_seconds'] for a in summary if a['arm'] in interrupted_names)+interruption
    new_worker_seconds = completed_seconds+interruption-sum(r['seconds'] for r in cached)
    controller_span = (datetime.datetime.fromisoformat(progress['utc'])-
                       datetime.datetime.fromisoformat(state['started_utc'])).total_seconds()
    elapsed_envelope = 2*controller_span
    assert elapsed_envelope >= new_worker_seconds
    copied = []
    for p in sources:
        assert sha(p) == before[str(p)], 'terminal snapshot changed during collection'
        name = p.name if p != ADAPTER else 'FROZEN_COLLECTOR_FULL.json'
        dest = SNAP/name
        shutil.copy2(p, dest)
        copied.append(dict(source=str(p), snapshot=str(dest.relative_to(ROOT)), bytes=dest.stat().st_size, sha256=sha(dest)))
    write(SNAP/'CALL_HASH_MANIFEST.json', dict(files=manifest, completions=302))
    scope = dict(utc=clock, verdict='ALL_CAP', certification_passed=True, keys=0,
      scheduler_status='expired', result_label=result['label'], result_complete_flag=result['complete'],
      interpretation='Terminal scheduler expiration combines with checkpointed STATE/PROGRESS; OPEN means bounded CAP_UNKNOWN, not an exhaustive refutation.',
      frozen_collector=dict(path=str(ADAPTER.relative_to(ROOT)), sha256=sha(ADAPTER), cubes=302, keys=0, passed=True),
      arms=summary, all_completed_statuses=dict(collections.Counter(r['grade']['status'] for r in records.values())),
      new_slot_completed_cube_calls=300, cached_completed_cube_calls=2, interrupted_calls=orphan,
      completed_call_seconds=completed_seconds, global_interruption_seconds=interruption,
      cumulative_worker_seconds_including_interruption=completed_seconds+interruption,
      cached_pre_slot_seconds=sum(r['seconds'] for r in cached),
      new_slot_worker_seconds_including_interruption=new_worker_seconds,
      new_slot_controller_elapsed_seconds=controller_span,
      new_slot_two_worker_elapsed_envelope_seconds=elapsed_envelope,
      unallocated_controller_launch_idle_capacity_seconds=elapsed_envelope-new_worker_seconds,
      elapsed_envelope_definition='Two times the persisted controller start-to-terminal-PROGRESS span; includes empty worker slots between calls. It is a capacity/pricing envelope, not additional executed numerical work or per-arm time.',
      interrupted_pair_total_seconds_including_overhead=combined,
      interruption_allocation_limit='The original STATE stores only one global interruption timer. Exactly L_plant1 and NULL_L have orphaned terminal calls. Their individual totals are bounded; their combined total and the global total are exact recorded sums. No arbitrary allocation is presented as measured.',
      cube_fraction_definition='Fraction of the83origin-root partition with a completed call; separate exhaustive closure is0for UNKNOWNroots and38/83forNULL_K. This is not fraction of legal puzzle keys or successful search progress. No depth1cube was run.',
      original_scheduler_log_sessions=1, snapshots=copied, source_code_pins=filepins,
      call_manifest_sha256=sha(SNAP/'CALL_HASH_MANIFEST.json'), no_eye_access=True,
      consequence='Rest this joint formulation; leading-family crib work has no joint-solver consumer. No model-family exclusion or6806-naming cost forecast follows from caps.')
    write(OUT/'COLLECTED964.json', scope)
    print(json.dumps({k: scope[k] for k in ('verdict', 'keys', 'completed_call_seconds', 'global_interruption_seconds', 'new_slot_worker_seconds_including_interruption')}))


if __name__ == '__main__':
    main()
