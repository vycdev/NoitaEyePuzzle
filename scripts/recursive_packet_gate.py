"""Export fresh synthetic inputs; seal selections before reading external answers."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import secrets
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/recursive_packet_recovery_v1'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def stamp(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def shuffle(deck, width):
    if len(deck) <= width:
        return deck
    return shuffle(deck[width:], width + 1) + deck[:width]


def encode(key, text):
    deck, cipher, states = list(key), [], []
    for p in text:
        cipher.append(deck[p])
        deck = shuffle(deck, p + 1)
        states.append(list(deck))
    return cipher, states


def decode(key, cipher, k):
    deck, text = list(key), []
    for c in cipher:
        p = deck.index(c)
        if p >= k:
            return None
        text.append(p)
        deck = shuffle(deck, p + 1)
    return text


def freeze_check(protocol):
    for name, expected in protocol['source_sha256'].items():
        assert stamp(ROOT / name)['sha256'] == expected, name


def prepare(protocol, deps, replay_seeds):
    controls = read(OUT / 'CONTROLS.json')
    assert controls['status'] == 'PASS_EXACT_KEY_SET_ORACLE'
    assert controls['protocol_sha256'] == stamp(OUT / 'PROTOCOL.json')['sha256']
    freeze_check(protocol)
    official = OUT == ROOT / 'results/recursive_packet_recovery_v1'
    assert replay_seeds is None or not official, 'Seeded replay must use a separate --out directory.'
    exchange = Path(tempfile.mkdtemp(prefix='NoitaRecursiveGate_'))
    solver_root, evaluator_root = exchange / 'solver', exchange / 'evaluator'
    solver_root.mkdir()
    evaluator_root.mkdir()
    shutil.copyfile(ROOT / 'scripts/recursive_packet_recovery.py', solver_root / 'worker.py')
    shutil.copyfile(OUT / 'PROTOCOL.json', solver_root / 'protocol.json')
    answers = []
    for case in range(4):
        seed = secrets.randbits(64) if replay_seeds is None else replay_seeds[case]
        rng = random.Random(seed)
        n, k, h = protocol['n'], protocol['k'], protocol['header_length']
        key = list(range(n))
        rng.shuffle(key)
        header = [rng.randrange(k) for _ in range(h)]
        first = rng.randrange(k)
        second = rng.choice([p for p in range(k) if p != first])
        texts, ciphers = [], []
        for i, length in enumerate(protocol['body_lengths']):
            tail = [rng.randrange(k) for _ in range(length - h)]
            if i < 2:
                tail[0] = (first, second)[i]
            text = header + tail
            cipher, states = encode(key, text)
            texts.append(text)
            ciphers.append(cipher)
        assert ciphers[0][:h] == ciphers[1][:h] and ciphers[0][h] != ciphers[1][h]
        withheld_text = header + [rng.randrange(k) for _ in range(protocol['withheld_length'] - h)]
        withheld_cipher, _ = encode(key, withheld_text)
        packet = {'n': n, 'k': k, 'bodies': ciphers,
                  'max_proto_bytes': protocol['max_proto_bytes']}
        save(solver_root / ('case%d.input.json' % case), packet)
        answers.append({'seed': seed, 'initial_key': key, 'plaintext': texts,
                        'post_prefix_deck': encode(key, header)[1][-1],
                        'withheld_plaintext': withheld_text, 'withheld_ciphertext': withheld_cipher})
    assert len({tuple(row['initial_key']) for row in answers}) == 4, 'Four distinct keys required; do not resample.'
    assert len({row['seed'] for row in answers}) == 4, 'Four distinct seeds required; do not resample.'
    save(evaluator_root / 'answers.json', answers)
    runtime = {'exchange': str(exchange), 'solver_root': str(solver_root),
               'evaluator_root': str(evaluator_root), 'deps': str(deps.resolve()),
               'fresh_official_gate': official and replay_seeds is None,
               'protocol_sha256': stamp(OUT / 'PROTOCOL.json')['sha256'],
               'worker_sha256': stamp(solver_root / 'worker.py')['sha256'],
               'answers': stamp(evaluator_root / 'answers.json'),
               'inputs': [stamp(solver_root / ('case%d.input.json' % i)) for i in range(4)],
               'isolation': 'Separate input-only process working directory and evaluator directory outside repository. No OS-permission isolation or model-wide blindness claim.'}
    save(exchange / 'RUNTIME.json', runtime)
    save(OUT / 'EXCHANGE.json', runtime)
    print(json.dumps({'prepared': 4, 'exchange': str(exchange), 'answer_contents_read': False}), flush=True)


def run(protocol, runtime):
    freeze_check(protocol)
    root = Path(runtime['solver_root'])
    assert stamp(root / 'worker.py')['sha256'] == runtime['worker_sha256']
    assert stamp(root / 'protocol.json')['sha256'] == runtime['protocol_sha256']
    runs = []
    for i in range(4):
        packet = root / ('case%d.input.json' % i)
        assert stamp(packet) == runtime['inputs'][i]
        output, log = root / ('case%d.output.json' % i), root / ('case%d.log' % i)
        assert not output.exists() and not log.exists(), 'Never rerun a prepared case.'
        start = time.monotonic()
        print(json.dumps({'case': i, 'state': 'started'}), flush=True)
        with log.open('xb') as handle:
            try:
                proc = subprocess.run([sys.executable, 'worker.py', 'solve', '--deps', runtime['deps'],
                                       '--protocol', 'protocol.json', '--packet', packet.name,
                                       '--output', output.name], cwd=root, stdout=handle, stderr=subprocess.STDOUT,
                                      timeout=protocol['outer_seconds'])
                state = 'FINISHED' if proc.returncode == 0 else 'PROCESS_ERROR'
            except subprocess.TimeoutExpired:
                state = 'OUTER_CAP'
        if not output.exists():
            save(output, {'status': state, 'capability': 'FAIL', 'exclusion': 'UNKNOWN'})
        result = read(output)
        record = {'case': i, 'process': state, 'elapsed_seconds': time.monotonic() - start,
                  'output_status': result['status'], 'model': result.get('model'),
                  'output': stamp(output), 'log': stamp(log)}
        runs.append(record)
        print(json.dumps(record), flush=True)
    save(OUT / 'RUN_RECORD.json', {'runs': runs, 'answers_opened': False})


def seal(runtime):
    root = Path(runtime['solver_root'])
    outputs = [stamp(root / ('case%d.output.json' % i)) for i in range(4)]
    inputs = [stamp(root / ('case%d.input.json' % i)) for i in range(4)]
    assert inputs == runtime['inputs']
    receipt = {'outputs': outputs, 'inputs': inputs, 'answers_opened': False,
               'worker': stamp(root / 'worker.py'), 'protocol': stamp(root / 'protocol.json'),
               'runtime': stamp(OUT / 'EXCHANGE.json'), 'run_record': stamp(OUT / 'RUN_RECORD.json')}
    save(Path(runtime['exchange']) / 'SEALED.json', receipt)
    save(OUT / 'SEALED.json', receipt)
    print('Four selections sealed; answer contents still unopened.')


def evaluate(protocol, runtime):
    root, evaluator = Path(runtime['solver_root']), Path(runtime['evaluator_root'])
    receipt = read(Path(runtime['exchange']) / 'SEALED.json')
    assert stamp(OUT / 'EXCHANGE.json') == receipt['runtime']
    assert stamp(OUT / 'RUN_RECORD.json') == receipt['run_record']
    runs = read(OUT / 'RUN_RECORD.json')['runs']
    assert [stamp(root / ('case%d.output.json' % i)) for i in range(4)] == receipt['outputs']
    assert [stamp(root / ('case%d.input.json' % i)) for i in range(4)] == receipt['inputs']
    assert stamp(evaluator / 'answers.json') == runtime['answers']
    answers = read(evaluator / 'answers.json')
    summaries = []
    h = protocol['header_length']
    for i, truth in enumerate(answers):
        output, packet = read(root / ('case%d.output.json' % i)), read(root / ('case%d.input.json' % i))
        # Independently re-encode each planted input before evaluating any selection.
        assert [encode(truth['initial_key'], text)[0] for text in truth['plaintext']] == packet['bodies']
        assert encode(truth['initial_key'], truth['withheld_plaintext'])[0] == truth['withheld_ciphertext']
        candidate = output.get('post_prefix_deck')
        key_match = candidate == truth['post_prefix_deck']
        replay = [decode(output['initial_key'], body, protocol['k']) for body in packet['bodies']] if candidate else []
        tail_match = bool(replay) and all(row is not None and row[h:] == text[h:]
                                        for row, text in zip(replay, truth['plaintext']))
        full_match = replay == truth['plaintext']
        heldout = decode(candidate, truth['withheld_ciphertext'][h:], protocol['k']) if candidate else None
        heldout_match = heldout == truth['withheld_plaintext'][h:]
        unique = output.get('unique_post_prefix_deck') is True
        assert runs[i]['case'] == i and runs[i]['output'] == receipt['outputs'][i]
        completed = runs[i]['process'] == 'FINISHED' and output['status'] == 'OPTIMAL'
        success = completed and key_match and unique and tail_match and heldout_match
        summaries.append({'case': i, 'seed': truth['seed'], 'selected_status': output['status'],
                          'completed_without_cap': completed,
                          'exact_post_prefix_state': key_match, 'proved_unique_state': unique,
                          'exact_initial_key': output.get('initial_key') == truth['initial_key'],
                          'exact_prefix_ranks': bool(replay) and replay[0][:h] == truth['plaintext'][0][:h],
                          'exact_training_suffixes': tail_match, 'exact_full_training_plaintext': full_match,
                          'exact_withheld_suffix': heldout_match, 'capability_success': success})
    successes = sum(row['capability_success'] for row in summaries)
    result = {'status': 'CAPABILITY_GATE_PASSED' if successes >= 3 else 'STOPPED_FAILED_CAPABILITY_GATE',
              'fresh_official_gate': runtime['fresh_official_gate'],
              'successes': successes, 'required': 3, 'cases': summaries,
              'equivalence': 'Exact full83-card state after the common8-event prefix; initial key and prefix plaintext scored separately. Equal state fixes every subsequent decoding, but this is not full plaintext recovery.',
              'matched_nulls_run': False, 'eye_recovery_run': False,
              'decision': 'Passing requires a separate matched-null run and independently checked predictions before an actual protocol. Failure stops this method version; no seed, budget, width or scorer tuning.',
              'answers': runtime['answers'], 'selection_seal': stamp(OUT / 'SEALED.json')}
    if not runtime['fresh_official_gate']:
        result['status'] = 'HISTORICAL_REPLAY_' + result['status']
    save(OUT / 'RESULT.json', result)
    print(json.dumps(result, indent=2))


def main():
    global OUT
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('prepare', 'run', 'seal', 'evaluate'))
    parser.add_argument('--deps')
    parser.add_argument('--seeds', nargs=4, type=int)
    parser.add_argument('--out', default=str(OUT))
    args = parser.parse_args()
    OUT = Path(args.out).resolve()
    protocol = read(OUT / 'PROTOCOL.json')
    freeze_check(protocol)
    if args.mode == 'prepare':
        prepare(protocol, Path(args.deps), args.seeds)
    else:
        runtime = read(OUT / 'EXCHANGE.json')
        {'run': lambda: run(protocol, runtime), 'seal': lambda: seal(runtime),
         'evaluate': lambda: evaluate(protocol, runtime)}[args.mode]()


if __name__ == '__main__':
    main()
