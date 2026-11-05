"""Separate exact-path call recount for step1045 puzzle runner controls."""
import sys
sys.dont_write_bytecode = True
import collections
import datetime
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/longjob_handover_1045_20261105'
G = ROOT/'results/tt1015_remainder_1045/generated'
OLD = ROOT/'results/tolerant_windows_1015_20261104'
ABC = {27: 'abcdefghijklmnopqrstuvwxyz ', 30: 'abcdefghijklmnopqrstuvwxyzäöå '}
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
S = [30, 30, 30, 6, 11, 6, 25, 25, 25]


def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()


def read(p):
    return json.loads(p.read_text())


def write(p, o):
    p.write_text(json.dumps(o, sort_keys=True, indent=2)+'\n')


def parse(p):
    v = p.read_text().split(); A = int(v[1]); B = int(v[2]); i = 11
    assert list(map(int, v[:4])) == [83, A, 9, A]
    assert float(v[4]) == 60 and list(map(int, v[5:11])) == [10000, 0, 0, -1, 1, 1]
    for d in [list(range(A)), list(range(A)), [0], [0]]:
        n = int(v[i]); i += 1
        assert list(map(int, v[i:i+n])) == d; i += n
    assert list(map(int, v[i:i+83])) == [-1]*83; i += 83
    ct, crib = [], []
    for b in range(B):
        n, m = map(int, v[i:i+2]); i += 2
        ct.append(list(map(int, v[i:i+n]))); i += n
        crib.append(list(map(int, v[i:i+m]))); i += m
    assert i == len(v) and list(map(len, ct)) == L and list(map(len, crib)) == S
    return A, ct, crib


def main():
    spec = importlib.util.spec_from_file_location('physical_recount1045', ROOT/'scripts/tol1001_physical.py')
    phy = importlib.util.module_from_spec(spec); spec.loader.exec_module(phy)
    draft = read(OLD/'REQUEST_DRAFT_1015.json'); bulk = read(ROOT/draft['bulk_path'])
    remaining = []; counts = collections.Counter()
    history = {r['name']: r for r in map(json.loads, (OLD/'generated/calls1015.jsonl').read_text().splitlines())}
    for arm in bulk:
        menu = read(ROOT/arm['menu_path']); allcalls = [(k, i) for k in ('real', 'D1', 'D2') for i in range(len(menu[k]))]
        done = {int(n.rsplit('r', 1)[-1]) for n in history if n.startswith('EYE1015_'+arm['id']+'_r')}
        pending = {x['rank'] for x in arm['remaining']}
        capped = {x['rank'] for x in arm['capped_submitted_ranks']}
        assert done.isdisjoint(pending) and capped.issubset(done)
        assert done | pending == set(range(1, len(allcalls)+1))
        for x in arm['remaining']:
            assert (x['kind'], x['index']) == allcalls[x['rank']-1]
            counts[arm['id']+':'+x['kind']] += 1
            remaining.append([arm['id'], x['rank'], x['kind'], x['index']])
    assert len(remaining) == 3904
    attempts = completed = witnesses = chars = 0
    groups = []; rawmatches = semanticmatches = 0; controller_wall = 0
    for name in ('replays', 'interrupted', 'uninterrupted'):
        base = G/'controls'/name; starts = sorted((base/'attempts').glob('*.start.json'))
        calls = sorted((base/'calls').glob('*.json')); attempts += len(starts)
        summaries = 0; no_summary = 0
        for start in starts:
            meta = read(start); op = base/meta['output_path']; ip = start.with_name(start.name.replace('.start.json', '.in'))
            assert sha(ip) == meta['input_sha256']
            A, ct, crib = parse(ip)
            raw = []
            for line in op.read_text().splitlines():
                try:
                    raw.append(json.loads(line))
                except json.JSONDecodeError:
                    break
            if raw and raw[-1].get('summary'):
                summaries += 1
            else:
                no_summary += 1
            for h in [x for x in raw if 'q' in x]:
                assert sorted(h['q']) == list(range(83)) and len(h['w']) == 4 and h['w'][2:] == [0, 0]
                assert all(0 <= x < A for x in h['w'][:2]) and list(map(len, h['text'])) == L
                assert phy.encrypt('M61_A4', h['w'], h['q'], h['text'], A) == ct
                assert phy.decode('M61_A4', h['w'], h['q'], ct, A) == h['text']
                witnesses += 1; chars += sum(L)
        for p in calls:
            r = read(p); assert sha(base/r['output_path']) == r['output_sha256']
            raw = list(map(json.loads, (base/r['output_path']).read_text().splitlines()))
            assert raw[-1]['status'] == r['status'] and raw[-1]['hits'] == r['hits']
            assert raw[-1]['exhaustive'] == r['exhaustive']
            completed += 1
            if name == 'replays':
                ref = list(map(json.loads, (ROOT/r['reference_output_path']).read_text().splitlines())) if 'reference_output_path' in r else None
                # The runner omits this path from the durable row; use the authenticated list.
                item = next(x for x in read(G/'controls/REPLAY_LIST.json')['calls'] if x['source_name'] == r['source_name'])
                assert sha(ROOT/item['output_path']) == r['reference_output_sha256']
                ref = list(map(json.loads, (ROOT/item['output_path']).read_text().splitlines()))
                strip = lambda rr: [{k: v for k, v in z.items() if k not in ('seconds', 'joint_seconds')} for z in rr]
                rawmatches += sha(base/r['output_path']) == sha(ROOT/item['output_path'])
                semanticmatches += strip(raw) == strip(ref)
        groups.append(dict(name=name, launched_attempts=len(starts), completed_calls=len(calls),
                           complete_engine_summaries=summaries, interrupted_attempts=no_summary))
    nulls = read(R/'HISTORICAL_NULLS1045.json')
    assert nulls['calls'] == len(nulls['receipts']) == 800
    assert all(x['hits'] == 0 and x['status'] == 'EMPTY' and x['exhaustive'] for x in nulls['receipts'])
    nulljobs = {j['name']: j for j in read(OLD/'generated/EYE_NULL_JOBS1015.json')}
    source = Path('/Users/vycdev/code/NoitaEyePuzzle')/OLD.relative_to(ROOT)/'generated'
    for x in nulls['receipts']:
        ip, op = source/'inputs'/(x['name']+'.in'), source/'outputs'/(x['name']+'.jsonl')
        assert sha(ip) == x['input_sha256'] and sha(op) == x['output_sha256']
        A, ct, crib = parse(ip); job = nulljobs[x['name']]
        assert A == job['A'] and ct == job['ct'] and crib == job['crib']
        raw = list(map(json.loads, op.read_text().splitlines()))
        assert raw[-1]['status'] == 'EMPTY' and raw[-1]['exhaustive'] and raw[-1]['hits'] == 0
        assert not any('q' in r for r in raw)
    result = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), passed=True,
                  pending_calls=len(remaining), pending_by_arm_and_kind=dict(counts),
                  independently_recounted_control_attempts=attempts, completed_control_calls=completed,
                  control_groups=groups, physical_witnesses=witnesses, physical_characters=chars,
                  replay_raw_output_matches=rawmatches, replay_semantic_output_matches=semanticmatches,
                  historical_eye_parent_nulls_reused=800, new_eye_menu_calls=0,
                  historical_null_packets_and_raw_output_hashes_independently_rechecked=True,
                  request_allowed=read(R/'RUNNER_CONTROLS1045.json')['request_allowed'],
                  no_completed_rank_retries=read(R/'KILL_RESUME1045.json')['no_completed_call_repeats'])
    write(R/'RECOUNT1045.json', result)
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
