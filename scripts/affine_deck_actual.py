"""Conditional actual/null release. Every scientific read requires the fresh gate.

No actual-input access occurs on import or --help. One frozen batch per field,
with matched nulls first and the real corpus last, permits immediate fit reading.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results/affine_track_a_20261017'
GEN = BASE / 'generated/actual_evaluator'
WIRE = ROOT / 'data/derived/messages.json'
WIRE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
WIRE_BYTES = 834847
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
GROUPS = [0, 0, 0, 2, 3, 4, 1, 1, 1]
PREFIX_LENGTHS = [24, 20, 15, 15, 15]
DEADLINE = datetime(2026, 10, 19, 8, 53, 13, tzinfo=timezone.utc)
CHECK_MS, WALL_SECONDS = 850000, 900


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(obj, out, indent=2); out.write('\n')


def gate():
    from affine_deck_gate import verify_freeze
    freeze = verify_freeze()
    receipt = json.loads((BASE / 'GATE_RESULT.json').read_bytes())
    if receipt.get('status') != 'PASS' or receipt.get('exact_passes', 0) < 3:
        raise RuntimeError('fresh complete-key/prediction gate has not passed')
    if receipt['freeze_sha256'] != sha((BASE / 'FREEZE.json').read_bytes()):
        raise RuntimeError('gate belongs to another source freeze')
    if datetime.now(timezone.utc) >= DEADLINE:
        raise RuntimeError('research deadline reached; do not release actual input')
    return freeze


def null_corpus(seed):
    rng = random.Random(seed)
    def extend(prefix, length):
        out = prefix[:]
        while len(out) < length:
            choices = [x for x in range(83) if not out or x != out[-1]]
            out.append(rng.choice(choices))
        return out
    common = extend([], 2)
    thirds = rng.sample([x for x in range(83) if x != common[-1]], 5)
    shared = [extend(common + [thirds[g]], PREFIX_LENGTHS[g]) for g in range(5)]
    branch = {g: rng.sample([x for x in range(83) if x != shared[g][-1]], GROUPS.count(g))
              for g in range(5)}
    counts = [0] * 5
    result = []
    for length, group in zip(LENGTHS, GROUPS):
        first = branch[group][counts[group]]; counts[group] += 1
        result.append(extend(shared[group] + [first], length))
    return result


def prepare(wt):
    frozen = gate()  # This precedes even stat/hash/read of the canonical scientific input.
    if wt.resolve() != Path(frozen['worktree']).resolve():
        raise RuntimeError('export worktree differs from frozen worker checkout')
    if GEN.exists() or (wt / 'generated/actual_inputs').exists():
        raise RuntimeError('preserve existing actual batch; no rerun')
    raw = WIRE.read_bytes()
    if len(raw) != WIRE_BYTES or sha(raw) != WIRE_SHA:
        raise RuntimeError('canonical source pin mismatch')
    messages = json.loads(raw)['messages']
    real = [messages[name]['values'][1:] for name in NAMES]
    if list(map(len, real)) != LENGTHS:
        raise RuntimeError('unexpected declared message lengths')
    if any(type(c) is not int or c not in range(83) for s in real for c in s):
        raise RuntimeError('invalid label inventory')
    if any(a == b for s in real for a, b in zip(s, s[1:])):
        raise RuntimeError('unexpected adjacent repeats')
    GEN.mkdir(parents=True)
    corpus = {'REAL': real, **{f'N{i:02}': null_corpus(170830 + i) for i in range(4)}}
    save(GEN / 'FULL_CORPORA.json', corpus)
    packets = []
    for q in (83, 101):
        # Actual last: all matched null outputs can be sealed before fit inspection.
        for name in ['N00', 'N01', 'N02', 'N03', 'REAL']:
            case_id = f'{name}_{q}'
            streams = [s[:4 * len(s) // 5] for s in corpus[name]]
            packet = {'schema': 'affine-deck-csp-v1', 'case_id': case_id, 'q': q,
                      'nlabels': 83, 'class_limit': 30, 'selector_policy': 'general',
                      'alphabet_capacity': 'Finnish29+SPACE=30; English26+SPACE=27 subset',
                      'reset': 'common_identity_apply_then_read0', 'streams': streams}
            path = wt / 'generated/actual_inputs' / f'{case_id}.json'
            save(path, packet)
            packets.append({'id': case_id, 'q': q, 'corpus': name, 'path': str(path),
                            'sha256': sha(path.read_bytes())})
    save(BASE / 'ACTUAL_PREPARATION.json', {'status': 'ONE_BATCH_RELEASED_AFTER_GATE',
         'wire_sha256': WIRE_SHA, 'framing': 'c0 metadata,c1 first action,headers processed,common reset0,forward',
         'full_corpora_sha256': sha((GEN / 'FULL_CORPORA.json').read_bytes()),
         'class_limit': 30, 'check_ms': CHECK_MS, 'wall_seconds': WALL_SECONDS,
         'packets': packets, 'worktree': str(wt), 'holdout': 'last fifth of each ordered stream',
         'null_seeds': [170830 + i for i in range(4)], 'no_fresh_message9_claim': True})
    print(json.dumps({'status': 'PREPARED', 'packets': len(packets)}))


def run(q, worker, deps):
    frozen = gate()
    prep = json.loads((BASE / 'ACTUAL_PREPARATION.json').read_bytes())
    wt = Path(prep['worktree']).resolve()
    worker, deps = worker.resolve(), deps.resolve()
    if wt != Path(frozen['worktree']).resolve() or worker != wt / 'worker/affine_deck_csp_log.py' or deps != wt / 'deps':
        raise RuntimeError('worker and dependencies must be the exact frozen worktree paths')
    if sha(worker.read_bytes()) != sha((ROOT / 'scripts/affine_deck_csp_log.py').read_bytes()):
        raise RuntimeError('worker differs from the frozen gated solver')
    seal = BASE / f'ACTUAL_SEALED_{q}.json'
    started_path = BASE / f'ACTUAL_RUN_STARTED_{q}.json'
    if seal.exists() or started_path.exists():
        raise RuntimeError('field batch already started; preserve interrupted runs without restarting')
    save(started_path, {'status': 'ONE_FIELD_ATTEMPT_STARTED', 'q': q,
                       'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                       'freeze_sha256': sha((BASE / 'FREEZE.json').read_bytes())})
    outputs = []
    env = os.environ.copy()
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env['PYTHONNOUSERSITE'] = '1'
    env.pop('PYTHONPATH', None)
    for row in [r for r in prep['packets'] if r['q'] == q]:
        path = Path(row['path'])
        if sha(path.read_bytes()) != row['sha256']:
            raise RuntimeError('training packet changed')
        out = GEN / f'{row["id"]}_OUTPUT.json'
        if out.exists():
            raise RuntimeError('preserve partial batch outputs; no restart')
        remaining = (DEADLINE - datetime.now(timezone.utc)).total_seconds() - 5
        if remaining <= 0:
            result = {'status': 'DEADLINE_CAP_UNKNOWN'}
            save(out, result)
        else:
            wall = min(WALL_SECONDS, remaining)
            cmd = [sys.executable, str(worker), '--packet', str(path), '--output', str(out),
                   '--deps', str(deps), '--timeout-ms', str(CHECK_MS), '--seed', '1701']
            started = time.monotonic()
            try:
                proc = subprocess.run(cmd, cwd=wt, env=env, capture_output=True, text=True, timeout=wall)
                if proc.returncode:
                    if out.exists():
                        raise RuntimeError('failed worker wrote an output: inspect before any restart')
                    save(out, {'status': 'CRASH_UNKNOWN', 'exit_code': proc.returncode})
            except subprocess.TimeoutExpired:
                if out.exists():
                    raise RuntimeError('wall timeout with output present: preserve and inspect')
                save(out, {'status': 'WALL_CAP_UNKNOWN', 'wall_seconds': wall})
            result = json.loads(out.read_bytes())
            result['parent_elapsed_seconds'] = time.monotonic() - started
        outputs.append({'id': row['id'], 'path': str(out), 'sha256': sha(out.read_bytes()),
                        'status': result['status'], 'parent_elapsed_seconds': result.get('parent_elapsed_seconds')})
        print(json.dumps({'id': row['id'], 'status': result['status']}), flush=True)
    save(seal, {'status': 'FIVE_OUTPUTS_SEALED', 'q': q, 'outputs': outputs})


def analyze(full, result, q):
    coords = result.get('label_coordinates')
    acts = result.get('actions')
    if not coords or any(x is None for x in coords) or not acts:
        return {'status': 'NO_COMPLETE_COORDINATE_MAP', 'readable_plaintext': None,
                'readability': 'NOT_ASSESSED'}
    active = {j: row for j, row in enumerate(acts) if row is not None}
    occupied = set(coords)
    decoded, predictions, witnesses = [], [], []
    for stream in full:
        states, previous, history = {1}, 0, []
        transitions, widths, passed = [], [], 0
        cut = 4 * len(stream) // 5
        for t, label in enumerate(stream):
            target = coords[label]
            choices = {(previous + u * a['r']) % q for u in states for a in active.values()}
            choices &= occupied
            if t >= cut:
                widths.append(len(choices)); passed += target in choices
            edges = [(u, j, u * pow(a['a'], -1, q) % q)
                     for u in states for j, a in active.items() if (previous + u * a['r']) % q == target]
            transitions.append(edges)
            states = {v for _, _, v in edges}; previous = target
            history.append(set(states))
        possible = set(states); letters = []; viable_layers = [None] * (len(stream) + 1)
        viable_layers[-1] = set(states)
        for edges in reversed(transitions):
            viable = [(u, j, v) for u, j, v in edges if v in possible]
            letters.append(sorted({j for _, j, _ in viable})); possible = {u for u, _, _ in viable}
            viable_layers[len(stream) - len(letters)] = set(possible)
        letters.reverse()
        decoded.append(letters)
        if states:
            u, witness = 1, []
            for t, edges in enumerate(transitions):
                options = sorted((j, v) for old, j, v in edges if old == u and v in viable_layers[t + 1])
                j, u = options[0]; witness.append(j)
            witnesses.append(witness)
        else:
            witnesses.append(None)
        predictions.append({'checked': len(stream) - cut, 'membership_passes': passed,
                            'possible_full_trace': bool(states),
                            'mean_prediction_set_size': sum(widths) / len(widths) if widths else 0,
                            'max_prediction_set_size': max(widths, default=0)})
    all_fit = all(row['possible_full_trace'] for row in predictions)
    unique = all_fit and all(len(s) == 1 for msg in decoded for s in msg)
    replay_events = 0
    if all_fit:
        from affine_deck_csp import replay
        action_bank = [(row['a'], row['r']) if row is not None else None for row in acts]
        replay_events = replay(full, coords, action_bank, q, witnesses)
    return {'status': 'FULL_TRACE_FIT' if all_fit else 'FIRST_KEY_PREDICTION_FAILED',
            'active_actions': len(active), 'unused_action_parameters_filled': False,
            'predictions': predictions, 'unique_anonymous_action_trace': unique,
            'anonymous_action_sets': decoded, 'readable_plaintext': None,
            'readability': 'NOT_ASSESSED_PENDING_SEMANTIC_ASSIGNMENT',
            'materialized_witness_replay_events': replay_events,
            'witness_is_unique_anonymous_action_trace': unique,
            'semantic_status': 'Unassigned substitution classes, not human letter identities.'}


def evaluate(q):
    gate()
    seal = json.loads((BASE / f'ACTUAL_SEALED_{q}.json').read_bytes())
    if len(seal['outputs']) != 5:
        raise RuntimeError('all matched field outputs must be sealed before full-input evaluation')
    for row in seal['outputs']:
        if sha(Path(row['path']).read_bytes()) != row['sha256']:
            raise RuntimeError('sealed output changed')
    prep = json.loads((BASE / 'ACTUAL_PREPARATION.json').read_bytes())
    full_raw = (GEN / 'FULL_CORPORA.json').read_bytes()
    if sha(full_raw) != prep['full_corpora_sha256']:
        raise RuntimeError('sealed holdout corpus changed; do not grade')
    corpora = json.loads(full_raw)
    rows = []
    for row in seal['outputs']:
        result = json.loads(Path(row['path']).read_bytes())
        summary = {'id': row['id'], 'status': result['status'], 'nodes_or_stats': result.get('statistics', {})}
        if result['status'].startswith('SAT'):
            full = corpora[row['id'].rsplit('_', 1)[0]]
            reading = analyze(full, result, q)
            readpath = GEN / f'{row["id"]}_ANONYMOUS_READING.json'
            save(readpath, reading)
            summary['fit_status'] = reading['status']; summary['reading_path'] = str(readpath)
            summary['reading_sha256'] = sha(readpath.read_bytes())
        rows.append(summary)
    receipt = {'status': 'FROZEN_FIELD_BATCH_COMPLETED', 'q': q, 'class_limit': 30, 'cases': rows,
               'framing': 'metadata c0,forward,common reset0,headers ordinary actions,no hidden empty steps',
               'scope': 'at most30 arbitrary affine action pairs and any injective83-label coordinate map',
               'heldout_claim': 'Prospective fit holdout only; allnine messages historically exposed.',
               'source_sha256': sha(Path(__file__).read_bytes())}
    save(BASE / f'ACTUAL_RESULT_{q}.json', receipt)
    print(json.dumps({'q': q, 'status': receipt['status'], 'cases': [{'id': r['id'], 'status': r['status']} for r in rows]}))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['prepare', 'run', 'evaluate', 'self-test'])
    p.add_argument('--worktree', type=Path)
    p.add_argument('--worker', type=Path)
    p.add_argument('--deps', type=Path)
    p.add_argument('--field', type=int, choices=[83, 101])
    args = p.parse_args()
    if args.mode == 'prepare':
        if args.worktree is None: p.error('--worktree required')
        prepare(args.worktree.resolve())
    elif args.mode == 'run':
        if None in (args.field, args.worker, args.deps): p.error('--field/--worker/--deps required')
        run(args.field, args.worker, args.deps)
    elif args.mode == 'evaluate':
        if args.field is None: p.error('--field required')
        evaluate(args.field)
    else:
        a = null_corpus(170830)
        assert list(map(len, a)) == LENGTHS
        assert all(x != y for s in a for x, y in zip(s, s[1:]))
        assert len({tuple(s[:2]) for s in a}) == 1
        assert len({tuple(s[:15]) for s in a}) == 5
        assert len({tuple(a[i][:24]) for i in [0, 1, 2]}) == 1
        assert len({tuple(a[i][:20]) for i in [6, 7, 8]}) == 1
        print(json.dumps({'status': 'PASS', 'actual_input_reads': 0, 'null_geometry_only': True}))


if __name__ == '__main__':
    main()
