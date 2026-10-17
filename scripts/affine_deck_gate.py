"""Frozen unknown-deck affine recovery gate; never opens an Eye input.

Answers live outside the sparse worker checkout. run/status/prepare do not
read them. This is an input export, not operating-system access isolation.
No actual-data release is implemented. First keys are sealed before evaluation.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import random
import shutil
import subprocess
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results/affine_track_a_20261017'
DEFAULT_WT = Path('C:/Users/Vycto/.codex/worktrees/affine-deck-track-a/NoitaEyePuzzle')
DEFAULT_PRIVATE = ROOT.parent / 'NoitaEyePuzzle-affine-evaluator-20261017'
DEADLINE = datetime(2026, 10, 19, 8, 53, 13, tzinfo=timezone.utc)
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
SPECS = [('H01', 83, 27), ('H02', 83, 30), ('H03', 101, 27), ('H04', 101, 30)]
CHECK_MS, WALL_SECONDS, RANDOM_SEED = 850000, 900, 1701
RESET = 'common_identity_apply_then_read0'
PREPARE_PATH = BASE / 'GATE_PREPARATION.json'
FREEZE_PATH = BASE / 'FREEZE.json'
GENERATION_PATH = BASE / 'GATE_GENERATION.json'
SEAL_PATH = BASE / 'GATE_SEALED_OUTPUTS.json'
RESULT_PATH = BASE / 'GATE_RESULT.json'
ROOT_FILES = [
    'scripts/affine_deck_gate.py', 'scripts/affine_deck_csp.py',
    'scripts/affine_deck_csp_log.py', 'scripts/affine_deck_public.py',
    'scripts/affine_deck_benchmark.py', 'notes/TRACK_A_AFFINE_20261017.md',
    'results/affine_track_a_20261017/DEPENDENCY.json',
]


def now():
    return datetime.now(timezone.utc)


def utc():
    return now().isoformat()


def before_deadline():
    if now() >= DEADLINE:
        raise RuntimeError('Research deadline reached; no new preparation/generation/recovery run.')


def below(path, parent):
    try:
        Path(path).resolve().relative_to(Path(parent).resolve())
        return True
    except ValueError:
        return False


def plain_path(path):
    """Reject existing symlink/reparse ancestors before filesystem operations."""
    path = Path(path).absolute()
    for item in [path, *path.parents]:
        if item.exists() or item.is_symlink():
            stat = item.lstat()
            if item.is_symlink() or getattr(stat, 'st_file_attributes', 0) & 0x400:
                raise ValueError('Symlink/reparse path forbidden: ' + str(item))
    return path


def pin(path):
    path = plain_path(path)
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def check_pin(item):
    actual = pin(item['path'])
    if actual != item:
        raise ValueError('Pinned file changed: ' + item['path'])
    return actual


def load(path):
    return json.loads(plain_path(path).read_text(encoding='utf-8'))


def save(path, obj):
    path = plain_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode('utf-8')
    with path.open('xb') as handle:
        handle.write(raw)
    return pin(path)


def copy_new(source, destination):
    source, destination = plain_path(source), plain_path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with source.open('rb') as incoming, destination.open('xb') as outgoing:
        shutil.copyfileobj(incoming, outgoing)
    return pin(destination)


def git_bytes(relative):
    answer = subprocess.run(
        ['git', '-C', str(ROOT), 'show', 'HEAD:' + relative.replace('\\', '/')],
        check=True, capture_output=True)
    return answer.stdout


def committed(path):
    path = Path(path).resolve()
    relative = path.relative_to(ROOT.resolve()).as_posix()
    if git_bytes(relative) != path.read_bytes():
        raise ValueError('File must be tracked, committed, and byte-identical at HEAD: ' + relative)


def source_files():
    names = ROOT_FILES[:]
    if (ROOT / 'scripts/affine_deck_actual.py').exists():
        names.append('scripts/affine_deck_actual.py')
    return [ROOT / name for name in names]


def private_location(path, wt):
    path, wt = plain_path(path), plain_path(wt)
    if below(path, wt) or below(wt, path) or below(path, ROOT):
        raise ValueError('Evaluator directory must be outside worker and main checkout.')
    return path


def announce(**values):
    print(json.dumps(values, sort_keys=True), flush=True)


def prepare(args):
    before_deadline()
    if PREPARE_PATH.exists() or FREEZE_PATH.exists():
        raise ValueError('Preserve previous gate preparation/freeze.')
    wt = plain_path(args.worktree)
    private = private_location(args.private_dir, wt)
    if not wt.is_dir() or private.exists():
        raise ValueError('Need existing sparse worker checkout and fresh evaluator directory.')
    if {p.name for p in wt.iterdir()} - {'.git', 'AGENTS.md'}:
        raise ValueError('Worker must contain only .git and AGENTS.md before prepare.')
    if not (wt / '.git').exists():
        raise ValueError('Expected registered sparse task worktree.')
    receipt_path, wheel_path = plain_path(args.wheel_receipt), plain_path(args.wheel)
    receipt, wheel_pin = load(receipt_path), pin(wheel_path)
    if (wheel_path.name != receipt['filename'] or wheel_pin['bytes'] != receipt['bytes']
            or wheel_pin['sha256'] != receipt['sha256']):
        raise ValueError('Wheel does not match prevalidated dependency receipt.')
    if receipt_path.resolve() != (BASE / 'DEPENDENCY.json').resolve():
        raise ValueError('Use the exact declared dependency receipt.')
    copies = [copy_new(ROOT / 'scripts' / name, wt / 'worker' / name)
              for name in ('affine_deck_csp.py', 'affine_deck_csp_log.py')]
    deps = plain_path(wt / 'deps')
    deps.mkdir()
    dependency_files = []
    with zipfile.ZipFile(wheel_path) as wheel:
        names = set()
        for item in wheel.infolist():
            name, parts = item.filename, PurePosixPath(item.filename)
            if ('\\' in name or ':' in name or parts.is_absolute()
                    or any(p in ('..', '') for p in parts.parts) or name in names
                    or (item.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError('Unsafe/duplicate wheel member.')
            names.add(name)
            target = deps.joinpath(*parts.parts)
            if not below(target, deps):
                raise ValueError('Wheel extraction escaped destination.')
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as handle:
                    handle.write(wheel.read(item))
                dependency_files.append(pin(target))
    for folder in ('packets', 'outputs'):
        (wt / folder).mkdir()
    save(PREPARE_PATH, {
        'schema': 'affine-deck-gate-preparation-v1', 'created_utc': utc(),
        'worktree': str(wt), 'private_directory': str(private),
        'worker_pins': copies, 'dependency_pins': dependency_files,
        'wheel_pin': wheel_pin, 'dependency_receipt_pin': pin(receipt_path),
        'root_pins': [pin(p) for p in source_files()],
        'isolation': 'Sparse exact export; not operating-system access isolation.',
        'fresh_keys_generated': False, 'actual_input_runs': 0,
    })
    announce(status='PREPARED', exported_workers=len(copies), dependency_files=len(dependency_files))


def freeze(args):
    before_deadline()
    if FREEZE_PATH.exists():
        raise ValueError('Preserve existing freeze.')
    preparation = load(PREPARE_PATH)
    for item in preparation['worker_pins'] + preparation['dependency_pins']:
        check_pin(item)
    check_pin(preparation['wheel_pin'])
    check_pin(preparation['dependency_receipt_pin'])
    for name in ('affine_deck_csp.py', 'affine_deck_csp_log.py'):
        if (ROOT / 'scripts' / name).read_bytes() != (Path(preparation['worktree']) / 'worker' / name).read_bytes():
            raise ValueError('Worker copy is stale.')
    record = {
        'schema': 'affine-deck-gate-freeze-v1', 'created_utc': utc(),
        'deadline_utc': DEADLINE.isoformat(),
        'worktree': preparation['worktree'], 'private_directory': preparation['private_directory'],
        'worker_pins': preparation['worker_pins'], 'dependency_pins': preparation['dependency_pins'],
        'wheel_pin': preparation['wheel_pin'], 'dependency_receipt_pin': preparation['dependency_receipt_pin'],
        'root_pins': [pin(p) for p in source_files()], 'preparation_pin': pin(PREPARE_PATH),
        'worker': 'affine_deck_csp_log.py', 'check_ms': CHECK_MS,
        'external_wall_seconds': WALL_SECONDS, 'random_seed': RANDOM_SEED,
        'cases': [{'case_id': c, 'q': q, 'k': k} for c, q, k in SPECS],
        'lengths': LENGTHS, 'training_split': 'floor(4*length/5) prefix; ordered suffix withheld',
        'framing': {
            'reset': RESET, 'initial_state': [1, 0],
            'read_update': 'apply whole affine deck then read position0',
            'marker': 'c0 external metadata, absent from event arrays',
            'first_text': 'c1', 'header': '15 action events carried into body',
            'direction': 'forward',
            'q101_empty': '18 empty positions; hole emissions forbidden; no hidden skips',
        },
        'plant': {
            'labels': 83, 'coordinates': 'Uniform ordered sample without replacement from Fq.',
            'actions': 'Independent uniform nonzero a; distinct uniformly sampled nonzero r; b=-a*r.',
            'plaintext': 'Uniform among admissible actions; F101 conditioned on used-label emission.',
            'geometry': 'All9 share2; first3 share24; last3 share20; middle3 singleton15. Distinct branch actions at3 and25/21.',
            'failure': 'No resampling awkward keys, absent support, or construction failure; count as failure.',
            'secret_seed': 'Fresh256bit seed in evaluator directory only; no key/seed in public case IDs.',
        },
        'worker_selector_policy': 'general',
        'gauge': 'Scale by inverse first-stream first observed difference, no translation; classes by first occurrence across flattened training prefixes.',
        'exact_key': 'All83 coordinates and allK a,r,b; all labels/actions must have training support; never fill unknowns.',
        'success': 'At least3of4 exact complete keys, exact anonymous training/withheld plaintext, all known-action withheld predictions, independent full materialized-deck replay within budget.',
        'sealing': 'Seal each raw result or UNKNOWN receipt and all four hashes before private-suite read.',
        'null_and_actual': 'Not implemented/released here; no Eye input access.',
        'tuning': 'No source/budget/packet changes after answers; failed/capped cases remain failures.',
    }
    save(FREEZE_PATH, record)
    announce(status='FROZEN_NEEDS_COMMIT', path=str(FREEZE_PATH))


def verify_freeze(freeze_path=FREEZE_PATH):
    freeze_path = plain_path(freeze_path)
    record = load(freeze_path)
    if record['schema'] != 'affine-deck-gate-freeze-v1':
        raise ValueError('Unrecognized gate freeze.')
    committed(freeze_path)
    for item in record['root_pins']:
        check_pin(item)
        committed(item['path'])
    check_pin(record['preparation_pin'])
    committed(record['preparation_pin']['path'])
    for item in record['worker_pins'] + record['dependency_pins']:
        check_pin(item)
    check_pin(record['wheel_pin'])
    check_pin(record['dependency_receipt_pin'])
    private_location(record['private_directory'], record['worktree'])
    if (record['check_ms'], record['external_wall_seconds'], record['random_seed']) != (CHECK_MS, WALL_SECONDS, RANDOM_SEED):
        raise ValueError('Unexpected frozen budget.')
    return record


def choices(state, actions, occupied, q):
    u, v = state
    return [j for j, (_, r) in enumerate(actions) if (v + u * r) % q in occupied]


def advance(state, action, q):
    u, v = state
    a, r = action
    return (u * pow(a, -1, q) % q, (v + u * r) % q)


def construct_case(q, k, rng):
    coordinates = rng.sample(range(q), 83)
    actions = [(rng.randrange(1, q), r) for r in rng.sample(range(1, q), k)]
    occupied = set(coordinates)
    inverse = {x: i for i, x in enumerate(coordinates)}

    def append_random(plain, state, length):
        while len(plain) < length:
            legal = choices(state, actions, occupied, q)
            if not legal:
                raise ValueError('No admissible next action; no resampling permitted.')
            j = rng.choice(legal)
            plain.append(j)
            state = advance(state, actions[j], q)
        return plain, state

    common, common_state = append_random([], (1, 0), 2)
    branches = choices(common_state, actions, occupied, q)
    if len(branches) < 5:
        raise ValueError('Insufficient legal header branches; no resampling.')
    firsts = rng.sample(branches, 5)
    groups = [([0, 1, 2], 24), ([3], 15), ([4], 15), ([5], 15), ([6, 7, 8], 20)]
    plains = [None] * 9
    for (members, prefix_length), first in zip(groups, firsts, strict=True):
        prefix = common + [first]
        state = advance(common_state, actions[first], q)
        prefix, state = append_random(prefix, state, prefix_length)
        if len(members) > 1:
            legal = choices(state, actions, occupied, q)
            if len(legal) < len(members):
                raise ValueError('Insufficient legal post-header branches; no resampling.')
            nexts = rng.sample(legal, len(members))
        else:
            nexts = [None]
        for number, next_j in zip(members, nexts, strict=True):
            plain, current = prefix[:], state
            if next_j is not None:
                plain.append(next_j)
                current = advance(current, actions[next_j], q)
            plains[number], _ = append_random(plain, current, LENGTHS[number])
    streams = []
    for plain in plains:
        state, stream = (1, 0), []
        for j in plain:
            state = advance(state, actions[j], q)
            stream.append(inverse[state[1]])
        streams.append(stream)
    splits = [4 * n // 5 for n in LENGTHS]
    training = [s[:n] for s, n in zip(streams, splits, strict=True)]
    training_plain = [p[:n] for p, n in zip(plains, splits, strict=True)]
    names = list(dict.fromkeys(j for p in training_plain for j in p))
    supported_actions = len(names)
    names.extend(j for j in range(k) if j not in names)
    rename = {j: i for i, j in enumerate(names)}
    delta = (coordinates[streams[0][1]] - coordinates[streams[0][0]]) % q
    scale = pow(delta, -1, q)
    canon_coords = [x * scale % q for x in coordinates]
    canon_actions = [{'a': actions[j][0], 'r': actions[j][1] * scale % q,
                      'b': -actions[j][0] * actions[j][1] * scale % q} for j in names]
    canon_plain = [[rename[j] for j in p] for p in plains]
    truth = {
        'q': q, 'k': k, 'coordinates': canon_coords, 'actions': canon_actions,
        'streams': streams, 'plaintext': canon_plain, 'splits': splits,
        'supported_labels': len({c for s in training for c in s}),
        'supported_actions': supported_actions,
        'training_plaintext': [p[:n] for p, n in zip(canon_plain, splits, strict=True)],
    }
    return training, truth


def generate(args):
    before_deadline()
    record = verify_freeze()
    if GENERATION_PATH.exists():
        raise ValueError('Preserve previous generation; never regenerate after answers.')
    wt = Path(record['worktree'])
    private = private_location(record['private_directory'], wt)
    private.mkdir(parents=False, exist_ok=False)
    seed = os.urandom(32)
    with (private / 'secret_seed.bin').open('xb') as handle:
        handle.write(seed)
    truth_cases, public_cases = {}, []
    for case_id, q, k in SPECS:
        derived = hashlib.sha256(seed + case_id.encode('ascii')).digest()
        rng = random.Random(int.from_bytes(derived, 'big'))
        try:
            training, truth = construct_case(q, k, rng)
        except ValueError as error:
            truth_cases[case_id] = {'q': q, 'k': k, 'construction_failed': str(error)}
            public_cases.append({'case_id': case_id, 'q': q, 'k': k, 'status': 'CONSTRUCTION_FAILED'})
            continue
        packet = {
            'schema': 'affine-deck-csp-v1', 'case_id': case_id, 'q': q, 'nlabels': 83,
            'class_limit': k, 'selector_policy': 'general', 'reset': RESET, 'streams': training,
        }
        packet_pin = save(wt / 'packets' / (case_id + '.json'), packet)
        truth_cases[case_id] = truth
        public_cases.append({'case_id': case_id, 'q': q, 'k': k, 'status': 'READY', 'packet_pin': packet_pin})
    suite_pin = save(private / 'suite.json', {'schema': 'affine-deck-private-suite-v1', 'cases': truth_cases})
    save(GENERATION_PATH, {
        'schema': 'affine-deck-gate-generation-v1', 'created_utc': utc(),
        'freeze_sha256': pin(FREEZE_PATH)['sha256'], 'cases': public_cases,
        'private_suite_pin': suite_pin, 'secret_seed_bytes': 32,
        'seed_and_truth_exported_to_worker': False, 'actual_input_runs': 0,
    })
    announce(status='GENERATED', cases=len(public_cases), actual_input_runs=0)


def generation_for(record):
    generation = load(GENERATION_PATH)
    if generation['freeze_sha256'] != pin(FREEZE_PATH)['sha256']:
        raise ValueError('Generation is not bound to this freeze.')
    if [(c['case_id'], c['q'], c['k']) for c in generation['cases']] != SPECS:
        raise ValueError('Unexpected public cases/order.')
    wt = Path(record['worktree']).resolve()
    for case in generation['cases']:
        if case['status'] == 'READY':
            expected = wt / 'packets' / (case['case_id'] + '.json')
            if Path(case['packet_pin']['path']).resolve() != expected:
                raise ValueError('Unexpected packet location.')
            check_pin(case['packet_pin'])
    return generation


def run(args):
    before_deadline()
    record = verify_freeze()
    generation = generation_for(record)
    if SEAL_PATH.exists() or RESULT_PATH.exists():
        raise ValueError('First outputs already sealed/evaluated; no rerun allowed.')
    wt = Path(record['worktree'])
    dest = BASE / 'generated/gate_sealed_outputs'
    plain_path(dest).mkdir(parents=True, exist_ok=False)
    if any((wt / 'outputs').iterdir()):
        raise ValueError('Worker output directory must be fresh; preserve old results.')
    sealed = []
    env = os.environ.copy()
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env['PYTHONNOUSERSITE'] = '1'
    env.pop('PYTHONPATH', None)
    for case in generation['cases']:
        case_id = case['case_id']
        row = {'case_id': case_id, 'q': case['q'], 'k': case['k'],
               'started_utc': utc(), 'check_ms': CHECK_MS,
               'external_wall_seconds': WALL_SECONDS, 'random_seed': RANDOM_SEED}
        raw_pin = None
        remaining = (DEADLINE - now()).total_seconds() - 15
        if case['status'] != 'READY':
            row.update(status='CONSTRUCTION_FAILED_UNKNOWN', elapsed_seconds=0)
        elif remaining <= 0:
            row.update(status='DEADLINE_UNKNOWN', elapsed_seconds=0)
        else:
            cap = min(float(WALL_SECONDS), remaining)
            row['effective_wall_cap_seconds'] = cap
            output = wt / 'outputs' / (case_id + '.json')
            command = [sys.executable, str(wt / 'worker/affine_deck_csp_log.py'),
                       '--packet', case['packet_pin']['path'], '--output', str(output),
                       '--deps', str(wt / 'deps'), '--timeout-ms', str(CHECK_MS),
                       '--seed', str(RANDOM_SEED)]
            announce(case_id=case_id, status='RUNNING', wall_cap_seconds=cap)
            started = time.monotonic()
            stdout, stderr = b'', b''
            try:
                child = subprocess.run(command, cwd=wt, env=env, capture_output=True, timeout=cap)
                stdout, stderr = child.stdout, child.stderr
                row.update(exit_code=child.returncode,
                           status='WORKER_COMPLETED' if child.returncode == 0 and output.is_file()
                           else 'CRASH_UNKNOWN')
            except subprocess.TimeoutExpired as error:
                stdout, stderr = error.stdout or b'', error.stderr or b''
                row['status'] = 'WALL_CAP_UNKNOWN'
            except OSError as error:
                row.update(status='LAUNCH_UNKNOWN', error_type=type(error).__name__)
            row['elapsed_seconds'] = round(time.monotonic() - started, 6)
            # Preserve bytes even on caps/crashes; these are never recovery credit.
            for suffix, raw in (('STDOUT', stdout), ('STDERR', stderr)):
                path = dest / (case_id + '_' + suffix + '.txt')
                with path.open('xb') as handle:
                    handle.write(raw)
                row[suffix.lower() + '_pin'] = pin(path)
            if output.exists():
                raw_pin = copy_new(output, dest / (case_id + '_OUTPUT.json'))
                row['worker_output_pin'] = pin(output)
        row['finished_utc'] = utc()
        receipt_pin = save(dest / (case_id + '_RECEIPT.json'), row)
        sealed.append({'case_id': case_id, 'q': case['q'], 'k': case['k'],
                       'receipt_pin': receipt_pin, 'output_pin': raw_pin})
        announce(case_id=case_id, status=row['status'], elapsed_seconds=row['elapsed_seconds'])
    save(SEAL_PATH, {
        'schema': 'affine-deck-gate-all-outputs-sealed-v1', 'sealed_utc': utc(),
        'freeze_sha256': pin(FREEZE_PATH)['sha256'],
        'generation_pin': pin(GENERATION_PATH), 'cases': sealed,
        'all_four_sealed_before_evaluation': True, 'actual_input_runs': 0,
    })
    announce(status='ALL_FOUR_SEALED', cases=len(sealed))


def materialized_replay(streams, plaintext, coords, actions, q):
    """Independent position-array action replay, with distinguishable holes."""
    initial = [('empty', x) for x in range(q)]
    for label, x in enumerate(coords):
        initial[x] = label
    events = 0
    for stream, plain in zip(streams, plaintext, strict=True):
        deck = initial[:]
        for expected, j in zip(stream, plain, strict=True):
            action = actions[j]
            updated = [None] * q
            for old, card in enumerate(deck):
                updated[(action['a'] * old + action['b']) % q] = card
            if updated[0] != expected:
                return False, events
            deck = updated
            events += 1
    return True, events


def unique_decode(streams, coords, actions, q):
    decoded = []
    for stream in streams:
        u, v, plain = 1, 0, []
        for c in stream:
            choices_now = [j for j, action in enumerate(actions)
                           if (v + u * action['r']) % q == coords[c]]
            if len(choices_now) != 1:
                return None
            j = choices_now[0]
            plain.append(j)
            action = actions[j]
            v = coords[c]
            u = u * pow(action['a'], -1, q) % q
        decoded.append(plain)
    return decoded


def valid_candidate(candidate, q, k):
    coords, actions = candidate.get('label_coordinates'), candidate.get('actions')
    if not isinstance(coords, list) or len(coords) != 83:
        return False
    if any(type(x) is not int or x not in range(q) for x in coords) or len(set(coords)) != 83:
        return False
    if not isinstance(actions, list) or len(actions) != k:
        return False
    for action in actions:
        if not isinstance(action, dict) or set(action) != {'a', 'r', 'b'}:
            return False
        if any(type(action[name]) is not int for name in ('a', 'r', 'b')):
            return False
        if not (1 <= action['a'] < q and 0 <= action['r'] < q and 0 <= action['b'] < q):
            return False
        if action['b'] != -action['a'] * action['r'] % q:
            return False
    return len({(a['a'], a['r']) for a in actions}) == k


def compare_candidate(candidate, truth):
    q, k = truth['q'], truth['k']
    row = {
        'exact_complete_key': False, 'exact_training_plaintext': False,
        'exact_withheld_plaintext': False, 'withheld_transition_correct': 0,
        'withheld_transition_total': sum(len(s) - n for s, n in zip(truth['streams'], truth['splits'], strict=True)),
        'possible_next_label_membership_correct': 0,
        'unique_decode': False, 'materialized_full_replay': False,
        'materialized_full_replay_events': 0,
        'full_training_support': truth['supported_labels'] == 83 and truth['supported_actions'] == k,
        'passed': False,
    }
    if not valid_candidate(candidate, q, k):
        row['diagnostic'] = 'Missing/invalid complete key; no unknown entries filled.'
        return row
    coords, actions = candidate['label_coordinates'], candidate['actions']
    inverse = {x: c for c, x in enumerate(coords)}
    row['exact_complete_key'] = coords == truth['coordinates'] and actions == truth['actions']
    row['exact_training_plaintext'] = candidate.get('anonymous_plaintext') == truth['training_plaintext']
    decoded = unique_decode(truth['streams'], coords, actions, q)
    row['unique_decode'] = decoded is not None
    if decoded is not None:
        row['exact_withheld_plaintext'] = all(
            got[n:] == expected[n:] for got, expected, n in
            zip(decoded, truth['plaintext'], truth['splits'], strict=True))
        okay, events = materialized_replay(truth['streams'], decoded, coords, actions, q)
        row['materialized_full_replay'], row['materialized_full_replay_events'] = okay, events
    # These are exact predictions GIVEN the evaluator's known preceding actions.
    # The set-membership count below is explicitly not a unique plaintext prediction.
    for stream, plain, split in zip(truth['streams'], truth['plaintext'], truth['splits'], strict=True):
        u, v = 1, 0
        for t, (expected, j) in enumerate(zip(stream, plain, strict=True)):
            action = actions[j]
            next_x = (v + u * action['r']) % q
            if t >= split:
                row['withheld_transition_correct'] += inverse.get(next_x) == expected
                possible = {inverse.get((v + u * act['r']) % q) for act in actions}
                row['possible_next_label_membership_correct'] += expected in possible
            v = next_x
            u = u * pow(action['a'], -1, q) % q
    row['passed'] = all((
        row['full_training_support'], row['exact_complete_key'],
        row['exact_training_plaintext'], row['exact_withheld_plaintext'],
        row['unique_decode'], row['materialized_full_replay'],
        row['withheld_transition_correct'] == row['withheld_transition_total'],
    ))
    return row


def evaluate(args):
    before_deadline()
    record = verify_freeze()
    generation = generation_for(record)
    if RESULT_PATH.exists():
        raise ValueError('Answers already evaluated; no repeated evaluation/tuning.')
    seal = load(SEAL_PATH)
    if (seal['schema'] != 'affine-deck-gate-all-outputs-sealed-v1'
            or not seal['all_four_sealed_before_evaluation']
            or seal['freeze_sha256'] != pin(FREEZE_PATH)['sha256']
            or [(c['case_id'], c['q'], c['k']) for c in seal['cases']] != SPECS):
        raise ValueError('All four first outputs must be sealed before private answer access.')
    check_pin(seal['generation_pin'])
    for case in seal['cases']:
        check_pin(case['receipt_pin'])
        if case['output_pin']:
            check_pin(case['output_pin'])
    # This is the first answer read after construction; every output hash is now sealed.
    expected_suite = Path(record['private_directory']) / 'suite.json'
    if Path(generation['private_suite_pin']['path']).resolve() != expected_suite.resolve():
        raise ValueError('Unexpected evaluator suite location.')
    check_pin(generation['private_suite_pin'])
    suite = load(expected_suite)
    rows = []
    for public, sealed_case in zip(generation['cases'], seal['cases'], strict=True):
        case_id, q, k = public['case_id'], public['q'], public['k']
        receipt = load(sealed_case['receipt_pin']['path'])
        row = {'case_id': case_id, 'q': q, 'k': k, 'status': receipt['status'],
               'elapsed_seconds': receipt['elapsed_seconds'],
               'exact_complete_key': False, 'exact_training_plaintext': False,
               'exact_withheld_plaintext': False, 'withheld_transition_correct': 0,
               'withheld_transition_total': 0, 'passed': False,
               'output_pin': sealed_case['output_pin'], 'receipt_pin': sealed_case['receipt_pin']}
        truth = suite['cases'][case_id]
        if 'construction_failed' in truth:
            row['diagnostic'] = 'Unmodified fresh plant failed construction; counted failure.'
        elif receipt['status'] != 'WORKER_COMPLETED' or not sealed_case['output_pin']:
            row['diagnostic'] = 'Capped/crashed/not-run worker counts as gate failure and UNKNOWN recovery.'
        else:
            try:
                candidate = load(sealed_case['output_pin']['path'])
                row['status'] = candidate.get('status', 'MALFORMED_UNKNOWN')
                if (candidate.get('case_id') != case_id or candidate.get('q') != q
                        or candidate.get('class_limit') != k
                        or candidate.get('packet_sha256') != public['packet_pin']['sha256']
                        or candidate.get('timeout_ms') != CHECK_MS
                        or candidate.get('random_seed') != RANDOM_SEED
                        or candidate.get('source_sha256') != record['worker_pins'][1]['sha256']
                        or candidate.get('base_sha256') != record['worker_pins'][0]['sha256']):
                    raise ValueError('Candidate provenance/budget mismatch.')
                if row['status'].startswith('SAT'):
                    row.update(compare_candidate(candidate, truth))
                else:
                    row['diagnostic'] = 'No complete recovered key; no exclusion credit from a positive-control failure.'
            except (ValueError, TypeError, KeyError, IndexError) as error:
                row.update(status='INVALID_OUTPUT_UNKNOWN', passed=False,
                           diagnostic='Output validation failed: ' + type(error).__name__)
        if receipt['elapsed_seconds'] > receipt.get('effective_wall_cap_seconds', WALL_SECONDS):
            row.update(passed=False, diagnostic='External wall budget exceeded; counts as failure.')
        rows.append(row)
    exact_passes = sum(row['passed'] for row in rows)
    status = 'PASS' if exact_passes >= 3 else 'FAIL'
    save(RESULT_PATH, {
        'schema': 'affine-deck-gate-result-v1', 'evaluated_utc': utc(),
        'status': status, 'exact_passes': exact_passes, 'denominator': 4,
        'freeze_sha256': pin(FREEZE_PATH)['sha256'], 'seal_pin': pin(SEAL_PATH),
        'generation_pin': pin(GENERATION_PATH), 'cases': rows,
        'withheld_prediction_rule': 'Exact next label given known canonical action; unknown-plaintext possible-label membership is separate and earns no exact credit.',
        'full_key_rule': 'All83 coordinates and allK a,r,b exact under frozen scaling/name gauge; missing support fails.',
        'actual_input_runs': 0,
        'actual_release': 'NOT_IMPLEMENTED' if status == 'PASS' else 'BLOCKED_GATE_FAILED',
        'scope': 'Generic unknown-key recovery capability only; failure is not an affine-family exclusion.',
        'answer_access': 'All four first-output hashes sealed before private suite read; no post-answer tuning.',
    })
    announce(status=status, exact_passes=exact_passes, denominator=4, actual_input_runs=0)


def status(args):
    """Safe administrative view: never opens evaluator suite/seed or raw outputs."""
    result = {'deadline_utc': DEADLINE.isoformat(), 'now_utc': utc(), 'actual_input_runs': 0}
    for key, path in [('prepared', PREPARE_PATH), ('frozen', FREEZE_PATH),
                      ('generated', GENERATION_PATH), ('all_outputs_sealed', SEAL_PATH)]:
        result[key] = path.exists()
    if SEAL_PATH.exists():
        seal = load(SEAL_PATH)
        result['cases'] = []
        for case in seal['cases']:
            receipt = load(case['receipt_pin']['path'])
            result['cases'].append({key: receipt[key] for key in ('case_id', 'status', 'elapsed_seconds')})
    if RESULT_PATH.exists():
        final = load(RESULT_PATH)
        result.update(status=final['status'], exact_passes=final['exact_passes'])
    announce(**result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    preparation = sub.add_parser('prepare')
    preparation.add_argument('--worktree', type=Path, default=DEFAULT_WT)
    preparation.add_argument('--private-dir', type=Path, default=DEFAULT_PRIVATE)
    preparation.add_argument('--wheel', type=Path, default=BASE / 'generated/z3_solver-5.3.1.0-py3-none-win_amd64.whl')
    preparation.add_argument('--wheel-receipt', type=Path, default=BASE / 'DEPENDENCY.json')
    preparation.set_defaults(action=prepare)
    for name, action in [('freeze', freeze), ('generate', generate), ('run', run),
                         ('evaluate', evaluate), ('status', status)]:
        sub.add_parser(name).set_defaults(action=action)
    args = parser.parse_args()
    args.action(args)


if __name__ == '__main__':
    main()
