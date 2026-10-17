"""Public prefix-reversal controls and ONE fixed benchmark; zero fresh-gate credit."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time

DEADLINE = datetime(2026, 10, 19, 8, 53, 13, tzinfo=timezone.utc)
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
SEED = 17108327


def check_clock():
    if datetime.now(timezone.utc) >= DEADLINE:
        raise RuntimeError('Research deadline reached; no new public run.')


def pin(path):
    path = Path(path).resolve()
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def save(path, obj):
    with Path(path).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, indent=2, sort_keys=True)
        handle.write('\n')


def emit(initial, ranks):
    deck, stream = list(initial), []
    for rank in ranks:
        deck[:rank + 1] = deck[:rank + 1][::-1]
        stream.append(deck[0])
    return stream


def required(initial, streams):
    all_ranks = []
    for stream in streams:
        deck, ranks = list(initial), []
        for label in stream:
            rank = deck.index(label)
            ranks.append(rank)
            deck[:rank + 1] = deck[:rank + 1][::-1]
        all_ranks.append(ranks)
    return all_ranks


def oracle(packet):
    n = packet['deck_size']
    if n not in (3, 4):
        raise ValueError('Exhaustive oracle restricted to public n3/n4.')
    minimum = n
    for deck in itertools.permutations(range(n)):
        ranks = required(deck, packet['streams'])
        minimum = min(minimum, len({j for row in ranks for j in row}))
    return minimum <= packet['class_limit'], minimum


def worker(packet, args, rawdir, check_ms, wall_seconds):
    check_clock()
    case = packet['case_id']
    ipath, opath = rawdir / (case + '_INPUT.json'), rawdir / (case + '_OUTPUT.json')
    save(ipath, packet)
    remaining = (DEADLINE - datetime.now(timezone.utc)).total_seconds() - 15
    if remaining <= 0:
        raise RuntimeError('Insufficient time before research deadline.')
    cap = min(wall_seconds, remaining)
    command = [sys.executable, '-B', str(args.worker.resolve()), '--packet', str(ipath),
               '--output', str(opath), '--deps', str(args.deps.resolve()),
               '--timeout-ms', str(check_ms), '--seed', '1701']
    env = {k: os.environ[k] for k in ('SYSTEMROOT', 'WINDIR', 'PATH', 'PATHEXT', 'TEMP', 'TMP') if k in os.environ}
    env.update(PYTHONNOUSERSITE='1', PYTHONDONTWRITEBYTECODE='1')
    started, stdout, stderr = time.monotonic(), b'', b''
    result = {'status': 'LAUNCH_UNKNOWN'}
    try:
        child = subprocess.run(command, cwd=rawdir, env=env, capture_output=True, timeout=cap)
        stdout, stderr = child.stdout, child.stderr
        if child.returncode == 0 and opath.exists():
            result = json.loads(opath.read_text(encoding='utf-8'))
        else:
            result = {'status': 'CRASH_UNKNOWN', 'exit_code': child.returncode}
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b'', error.stderr or b''
        result = {'status': 'WALL_CAP_UNKNOWN'}
    except OSError as error:
        result = {'status': 'LAUNCH_UNKNOWN', 'error_type': type(error).__name__}
    for suffix, content in (('STDOUT', stdout), ('STDERR', stderr)):
        with (rawdir / (case + '_' + suffix + '.txt')).open('xb') as handle:
            handle.write(content)
    return result, {'case_id': case, 'status': result['status'], 'check_ms': check_ms,
                    'external_wall_cap_seconds': cap, 'elapsed_seconds': time.monotonic() - started}


def controls(args, rawdir):
    rng, rows = random.Random(SEED), []
    known_events = 0
    for n in (3, 4, 7, 83):
        initial = rng.sample(range(n), n)
        ranks = [[0, n - 1, 1, 0, 1, n - 1] * 3, [n - 1, 0, 0, 1] * 4]
        streams = [emit(initial, r) for r in ranks]
        if required(initial, streams) != ranks:
            raise AssertionError('Literal known-key rank recovery failed.')
        known_events += sum(map(len, ranks))
    for n in (3, 4):
        streams_bank = [
            [[0, 0, 0]], [[0, 1, 0, 1]], [[0], [1]],
            [[0, 1, 0], [0, 2, 0]], [[0, 1, 2, 0, 2], [0, 1, 0, 2]],
            [[0, 0, 1, 2, 2, 0], [1, 2, 0, 1]],
        ]
        for i, streams in enumerate(streams_bank):
            for k in (1, 2, n):
                packet = {'case_id': f'public_n{n}_p{i}_k{k}', 'deck_size': n,
                          'class_limit': k, 'streams': streams}
                expected, minimum = oracle(packet)
                answer, row = worker(packet, args, rawdir, 5000, 30)
                actual = answer['status'] in ('SAT_SUPPORTED', 'SAT_PARTIAL')
                row.update(oracle=expected, minimum_used_ranks=minimum,
                           matched=answer['status'] in ('SAT_SUPPORTED', 'SAT_PARTIAL', 'UNSAT') and actual == expected)
                rows.append(row)
                print(json.dumps({'case_id': row['case_id'], 'status': row['status'], 'matched': row['matched']}), flush=True)
    return {'status': 'PASS' if all(r['matched'] for r in rows) else 'FAIL',
            'cases': rows, 'literal_known_key_events': known_events,
            'oracle': 'Every initial permutation; derive each required rank by literal deck.index then reverse. Zero ranks and adjacent repeats are permitted.',
            'scope': 'Selected public n3/n4 feasibility packets, not a fresh recovery gate.'}


def benchmark_packet():
    rng, n, k = random.Random(SEED), 83, 27
    initial = rng.sample(range(n), n)
    bank = rng.sample(range(1, n - 1), k - 1) + [n - 1]
    rng.shuffle(bank)
    common = [rng.randrange(k) for _ in range(2)]
    branches = rng.sample(range(k), 5)
    plains = [None] * 9
    for (members, length), first in zip([([0, 1, 2], 24), ([3], 15), ([4], 15), ([5], 15), ([6, 7, 8], 20)], branches, strict=True):
        prefix = common + [first] + [rng.randrange(k) for _ in range(length - 3)]
        nexts = rng.sample(range(k), len(members))
        for index, next_j in zip(members, nexts, strict=True):
            plains[index] = prefix + [next_j] + [rng.randrange(k) for _ in range(LENGTHS[index] - length - 1)]
    streams = [emit(initial, [bank[j] for j in p]) for p in plains]
    split = [4 * length // 5 for length in LENGTHS]
    training = [s[:t] for s, t in zip(streams, split, strict=True)]
    names = list(dict.fromkeys(j for p, t in zip(plains, split, strict=True) for j in p[:t]))
    exercised = len(names)
    names += [j for j in range(k) if j not in names]
    rename = {j: i for i, j in enumerate(names)}
    canon = [[rename[j] for j in p] for p in plains]
    truth = {'initial_deck': initial, 'positions': [initial.index(label) for label in range(n)],
             'rank_bank': [bank[j] for j in names], 'plaintext': canon, 'streams': streams,
             'split': split, 'exercised_actions': exercised,
             'observed_labels': len({c for s in training for c in s})}
    return {'case_id': 'PUBLIC_BENCHMARK_ONCE', 'deck_size': n, 'class_limit': k, 'streams': training}, truth


def benchmark(args, rawdir):
    packet, truth = benchmark_packet()
    save(rawdir / 'PUBLIC_TRUTH.json', truth)
    answer, row = worker(packet, args, rawdir, 850000, 900)
    row.update(exact_complete_key=False, exact_training_plaintext=False,
               exact_withheld_plaintext=False, withheld_transition_correct=0,
               withheld_transition_total=sum(len(s) - t for s, t in zip(truth['streams'], truth['split'], strict=True)),
               materialized_replay=False, observed_labels=truth['observed_labels'],
               exercised_actions=truth['exercised_actions'])
    positions, bank = answer.get('positions'), answer.get('rank_bank')
    supported = (isinstance(positions, list) and len(positions) == 83 and
                 all(type(x) is int for x in positions) and set(positions) == set(range(83)) and
                 isinstance(bank, list) and len(bank) == 27 and len(set(bank)) == 27 and
                 all(type(j) is int and 0 <= j < 83 for j in bank))
    if answer['status'] in ('SAT_SUPPORTED', 'SAT_PARTIAL') and supported:
        initial = [None] * 83
        for label, position in enumerate(positions):
            initial[position] = label
        row['exact_complete_key'] = positions == truth['positions'] and bank == truth['rank_bank']
        row['exact_training_plaintext'] = answer.get('plaintext') == [p[:t] for p, t in zip(truth['plaintext'], truth['split'], strict=True)]
        recovered = required(initial, truth['streams'])
        if all(j in bank for p in recovered for j in p):
            decoded = [[bank.index(j) for j in p] for p in recovered]
            row['exact_withheld_plaintext'] = all(got[t:] == expected[t:] for got, expected, t in zip(decoded, truth['plaintext'], truth['split'], strict=True))
            row['materialized_replay'] = all(emit(initial, [bank[j] for j in p]) == s for p, s in zip(decoded, truth['streams'], strict=True))
        for plain, stream, split in zip(truth['plaintext'], truth['streams'], truth['split'], strict=True):
            predicted = emit(initial, [bank[j] for j in plain])
            row['withheld_transition_correct'] += sum(a == b for a, b in zip(predicted[split:], stream[split:], strict=True))
    row['complete_public_recovery'] = all((row['exact_complete_key'], row['exact_training_plaintext'], row['exact_withheld_plaintext'], row['materialized_replay'], row['observed_labels'] == 83, row['exercised_actions'] == 27, row['withheld_transition_correct'] == row['withheld_transition_total']))
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('controls', 'benchmark'), required=True)
    parser.add_argument('--worker', type=Path, required=True)
    parser.add_argument('--deps', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    check_clock()
    args.output_dir = args.output_dir.resolve()
    args.output_dir.mkdir(parents=True, exist_ok=False)
    rawdir = args.output_dir / 'generated'
    rawdir.mkdir()
    result = controls(args, rawdir) if args.mode == 'controls' else benchmark(args, rawdir)
    result.update(schema='prefix-deck-public-driver-v1', mode=args.mode, public_seed=SEED,
                  fresh_gate_credit=0, actual_input_runs=0, source_pin=pin(__file__),
                  worker_pin=pin(args.worker), dependencies=str(args.deps.resolve()),
                  check_seed=1701, deadline_utc=DEADLINE.isoformat(),
                  regeneration_command=subprocess.list2cmdline([sys.executable, str(Path(__file__).resolve()), *sys.argv[1:]]),
                  manifest=[pin(p) for p in sorted(rawdir.iterdir()) if p.is_file()])
    save(args.output_dir / ('CONTROL.json' if args.mode == 'controls' else 'BENCHMARK.json'), result)
    print(json.dumps({key: result.get(key) for key in ('mode', 'status', 'complete_public_recovery', 'fresh_gate_credit', 'actual_input_runs')}))


if __name__ == '__main__':
    main()
