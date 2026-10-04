"""Frozen synthetic full-size variable-unit/source calibration; no puzzle access."""
import argparse, hashlib, json, random, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOLVER = Path('scratch/variable_units_model_gap_v1/source_csp.py')
SOLVER_SHA256 = '2f381c13b640a90c915d41917dc841bae5e5cbd1b61022ed3ca4267a7dff28d7'
SEED_KEY = 2026100501
SEED_STREAM_FILLER = 2026100502
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
ALPHABET = 'ABCDEFGHIKLMNOPQRSTVXYZ'
UNIT_LENGTHS = (1, 2, 3)
NODE_CAP = 200000
PROCESS_TIMEOUT_SECONDS = 60
MAX_SOURCE_CHARS = 3000
FILLER_ENDS = 257
FILLER_BETWEEN = 17


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def write_exclusive(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write('\n')


def generate():
    rk = random.Random(SEED_KEY)
    key = {c: ''.join(rk.choice(ALPHABET) for _ in range(rk.choice(UNIT_LENGTHS)))
           for c in range(83)}
    rr = random.Random(SEED_STREAM_FILLER)
    prefix = list(range(83))
    rr.shuffle(prefix)
    bodies = [prefix]
    for wanted in LENGTHS[1:]:
        body = []
        while len(body) < wanted:
            candidate = rr.randrange(83)
            if not body or candidate != body[-1]:
                body.append(candidate)
        bodies.append(body)
    while len(bodies[0]) < LENGTHS[0]:
        candidate = rr.randrange(83)
        if candidate != bodies[0][-1]:
            bodies[0].append(candidate)
    if tuple(map(len, bodies)) != LENGTHS:
        raise RuntimeError('generated body length mismatch')
    if any(any(a == b for a, b in zip(body, body[1:])) for body in bodies):
        raise RuntimeError('adjacent repeated cipher labels')
    if set(bodies[0][:83]) != set(range(83)):
        raise RuntimeError('body-zero coverage prefix mismatch')
    plain = [''.join(key[c] for c in body) for body in bodies]
    starts, chunks = [], []
    filler_rng = random.Random(SEED_STREAM_FILLER + 17)
    def filler(n):
        return ''.join(filler_rng.choice(ALPHABET) for _ in range(n))
    source = filler(FILLER_ENDS)
    for i, bodytext in enumerate(plain):
        starts.append(len(source))
        source += bodytext
        if i + 1 < len(plain):
            source += filler(FILLER_BETWEEN)
    source += filler(FILLER_ENDS)
    if len(source) > MAX_SOURCE_CHARS:
        raise RuntimeError('frozen generated source exceeds declared 3000-character cap')
    return {
        'synthetic_only': True,
        'key': [[c, key[c]] for c in sorted(key)],
        'cipher_bodies': bodies,
        'plaintext_bodies': plain,
        'known_source_offsets': starts,
        'source_text': source,
        'alphabet': ALPHABET,
        'unit_length_domain': list(UNIT_LENGTHS),
        'body_lengths': list(LENGTHS),
        'no_adjacent_cipher_repeat': True,
        'all_83_labels_in_body0_prefix': True,
    }


def worker(case_path, out_path):
    source_path = Path.cwd() / SOLVER
    if sha(source_path.read_bytes()) != SOLVER_SHA256:
        raise RuntimeError('pinned finite-source solver hash mismatch')
    case = json.loads(case_path.read_text(encoding='utf-8'))
    sys.setrecursionlimit(5000)
    import importlib.util
    spec = importlib.util.spec_from_file_location('bounded_source_csp', source_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    record = module.solve(case['cipher_bodies'], [case['source_text']] * len(LENGTHS),
                          max_unit_length=3, node_cap=NODE_CAP)
    try:
        module.verify(case['cipher_bodies'], [case['source_text']] * len(LENGTHS), record)
        verification = 'returned_key_literal_substring_verified' if record['key'] else 'no_key_to_verify'
    except Exception as exc:
        verification = 'returned_key_verification_failed:' + type(exc).__name__
        record['status'] = 'UNKNOWN_WITNESS_CHECK_FAILURE'
        record['key'] = None
    result = {
        'status': record['status'],
        'solver_nodes': record['nodes'],
        'node_cap': NODE_CAP,
        'unit_length_domain': list(UNIT_LENGTHS),
        'body_lengths': list(LENGTHS),
        'source_characters': len(case['source_text']),
        'known_planted_source_offsets': case['known_source_offsets'],
        'known_plant_exactly_present': all(
            case['source_text'].startswith(text, offset)
            for text, offset in zip(case['plaintext_bodies'], case['known_source_offsets'])),
        'solver_key_returned': record['key'] is not None,
        'solver_key_verification': verification,
        'solver_key_matches_plant': record['key'] == {str(c): v for c, v in case['key']},
        'plaintext_claim': False,
    }
    write_exclusive(out_path, result)
    print(json.dumps(result, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--worker', action='store_true')
    parser.add_argument('--case', type=Path)
    parser.add_argument('--worker-output', type=Path)
    args = parser.parse_args()
    if args.worker:
        worker(args.case, args.worker_output)
        return
    started_path = HERE / 'STARTED.json'
    case_path = HERE / 'synthetic_case.json'
    result_path = HERE / 'worker_result.json'
    completion_path = HERE / 'completion.json'
    if any(p.exists() for p in (started_path, case_path, result_path, completion_path)):
        raise SystemExit('exclusive fresh output paths required')
    this_path = Path(__file__).resolve()
    solver_path = Path.cwd() / SOLVER
    started = {
        'schema': 'variable-units-fullsize-synthetic-started-v1',
        'hypothesis': 'One global map from each repeated cipher label to one nonempty 1..3-character string; unknown segmentation; each body is a contiguous substring at any offset of one finite synthetic source.',
        'design': {
            'body_lengths': list(LENGTHS), 'labels': list(range(83)),
            'key_seed': SEED_KEY, 'stream_and_filler_seed': SEED_STREAM_FILLER,
            'unit_lengths': list(UNIT_LENGTHS), 'plaintext_alphabet': ALPHABET,
            'duplicate_key_strings_allowed': True, 'no_adjacent_cipher_repeat': True,
            'body0_first83_events': 'seeded shuffle of all 83 labels; guarantees fit coverage',
            'source_layout': {'prefix_filler_chars': FILLER_ENDS, 'between_body_filler_chars': FILLER_BETWEEN,
                              'suffix_filler_chars': FILLER_ENDS, 'maximum_source_chars': MAX_SOURCE_CHARS},
            'solver_node_cap': NODE_CAP, 'process_timeout_seconds': PROCESS_TIMEOUT_SECONDS,
            'criterion': 'MATCHED only if the exact solver returns one global key that literal-verifies as a substring for every body; complete finite-source exhaustion is EXCLUDED; node cap/timeout is UNKNOWN.',
            'actual_or_corpus_data_read': False,
        },
        'authorities': {
            'producer': {'path': str(this_path), 'sha256': sha(this_path.read_bytes())},
            'solver': {'path': str(solver_path), 'sha256': sha(solver_path.read_bytes())},
        },
        'started_before_generation_and_solver': True,
    }
    if started['authorities']['solver']['sha256'] != SOLVER_SHA256:
        raise RuntimeError('solver does not match pinned prior synthetic matcher')
    write_exclusive(started_path, started)
    case = generate()
    write_exclusive(case_path, case)
    case_hash = sha(case_path.read_bytes())
    cmd = [sys.executable, str(this_path), '--worker', '--case', str(case_path.resolve()),
           '--worker-output', str(result_path.resolve())]
    t0 = time.monotonic()
    try:
        completed = subprocess.run(cmd, capture_output=True, text=True,
                                   timeout=PROCESS_TIMEOUT_SECONDS, check=False)
        elapsed = time.monotonic() - t0
        if completed.returncode != 0 or not result_path.exists():
            worker_status = 'UNKNOWN_WORKER_EXCEPTION'
            detail = (completed.stderr or completed.stdout)[-2000:]
            status = worker_status
        else:
            detail = completed.stdout[-2000:]
            worker_result = json.loads(result_path.read_text(encoding='utf-8'))
            status = worker_result['status']
    except subprocess.TimeoutExpired:
        elapsed = time.monotonic() - t0
        status = 'UNKNOWN_TIMEOUT'
        detail = 'worker terminated by parent at the fixed 60-second deadline'
    completion = {
        'schema': 'variable-units-fullsize-synthetic-completion-v1',
        'status': status,
        'elapsed_seconds': round(elapsed, 3),
        'started_sha256': sha(started_path.read_bytes()),
        'case_sha256': case_hash,
        'producer_sha256': sha(this_path.read_bytes()),
        'solver_sha256': sha(solver_path.read_bytes()),
        'worker_result_file_present': result_path.exists(),
        'worker_stdout_or_exception_tail': detail,
        'actual_or_corpus_data_read': False,
        'plaintext_claim': False,
    }
    write_exclusive(completion_path, completion)
    print(json.dumps(completion, sort_keys=True))

if __name__ == '__main__':
    main()
