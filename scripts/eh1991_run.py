"""Resume a ranked Separator16 puzzle attempt with a fixed reader command."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import fcntl
from functools import cache
from hashlib import file_digest, sha256
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True

from os1967_filter import Census, forced_equalities, members

ROOT = Path(__file__).resolve().parents[1]
MEMORY_BYTES = 5 << 30
HEARTBEAT_SECONDS = 30
THREAD_ENV = ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
              'MKL_NUM_THREADS', 'BLIS_NUM_THREADS', 'NUMEXPR_NUM_THREADS',
              'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE', 'POLARS_MAX_THREADS')
PUZZLE_LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def encode_json(obj):
    return (json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def pin(path, expected):
    if digest(path) != expected:
        raise ValueError(f'Hash mismatch for {path}')
    return path


def atomic(path, obj):
    tmp = path.with_name(path.name + '.tmp')
    with tmp.open('wb') as stream:
        stream.write(encode_json(obj))
        stream.flush()
        os.fsync(stream.fileno())
    tmp.replace(path)


def append(path, obj):
    with path.open('ab') as stream:
        stream.write(encode_json(obj))
        stream.flush()
        os.fsync(stream.fileno())


def path_at_root(relative):
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f'Expected a path inside this checkout: {relative}')
    return path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integers(row, count, bound):
    return (isinstance(row, list) and len(row) == count and
            all(type(value) is int and 0 <= value < bound for value in row))


def read_packet(path):
    packet = read(path)
    n, a, width = (packet[field] for field in ('n', 'a', 'width'))
    require(packet['format'] == 'separator16-bodies-v1', 'Unknown packet format')
    require(2 <= a <= n // 2 and 2 <= width <= n <= 83, 'Illegal packet dimensions')
    bodies = packet['ciphertext']
    require(len(bodies) == 9 and all(row and integers(row, len(row), n) for row in bodies),
            'Expected nine bounded, nonempty glyph bodies')
    if packet['kind'] != 'toy':
        require([len(row) for row in bodies] == PUZZLE_LENGTHS and (n, a, width) == (83, 27, 16),
                'Expected the full Separator16 puzzle shape')
    return packet


def verify_key(packet, guess, key):
    """Check model legality and replay each of the nine bodies from reset."""
    n, a, width = (packet[field] for field in ('n', 'a', 'width'))
    q, pull, sites, words = (key[field] for field in ('q', 'separator_row', 'sites', 'plaintext'))
    require(integers(q, n, n) and len(set(q)) == n and
            integers(pull, n, n) and len(set(pull)) == n, 'Invalid reset or space permutation')
    require(sum(i != p for i, p in enumerate(pull)) == width, 'Invalid space-move support')
    bank = set(sites)
    require(integers(sites, a, n) and len(bank) == a and
            all((p + 1) % n not in bank for p in bank), 'Invalid bank of reader sites')
    if 'separator_row' in packet:
        require(pull == packet['separator_row'], 'Key contradicts the supplied move')
    require(len(words) == 9, 'Expected nine plaintext bodies')
    for word, body, spaces in zip(words, packet['ciphertext'], guess['spaces'], strict=True):
        require(integers(word, len(body), a), 'Invalid plaintext length or symbol')
        require([i for i, symbol in enumerate(word[:guess['depth']]) if symbol == a - 1] == spaces,
                'Key contradicts the guessed space schedule')
        deck = q
        for symbol, glyph in zip(word, body, strict=True):
            require(deck[sites[symbol]] == glyph, 'Key fails exact re-encryption')
            deck = deck[1:] + deck[:1]
            if symbol == a - 1:
                deck = [deck[p] for p in pull]


@cache
def scorer(rule_path, source_path, table_path, books, alphabet_size):
    """Load the original 917 equations with the pinned tables and no legacy writers."""
    import ast
    from collections import Counter
    import numpy as np

    rule_text = rule_path.read_text().split('## Frozen calibrated rules', 1)[1]
    rules, _ = json.JSONDecoder().raw_decode(rule_text[rule_text.index('{'):])
    alpha = str(alphabet_size)
    rule = rules['word_order'][alpha]
    texts = [path.read_text().split() for path in books]
    counts = Counter(word for text in texts for word in text)
    pairs = Counter(pair for text in texts for pair in zip(text, text[1:]))
    model = dict(lp=np.load(table_path, allow_pickle=False), counts=counts, pairs=pairs,
                 total=sum(counts.values()), V=len(counts))
    names = {'features', 'features_v3', 'accepts_v3'}
    scope = dict(np=np, math=math, BASE=rules['base904'], ALPHAS=[rule['alpha']],
                 models=lambda _: model, alphabet=lambda _: 'abcdefghijklmnopqrstuvwxyz ')
    for path in source_path:
        tree = ast.parse(path.read_bytes(), filename=str(path))
        nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), scope)
    require(names <= scope.keys(), 'Missing frozen readability equations')
    return scope, rule


def readability(config, packet, key):
    if packet['kind'] == 'toy':
        return {'status': 'toy', 'accepted': False}
    data = config['readability']
    checked = lambda item: pin(path_at_root(item['path']), item['sha256'])
    scope, rule = scorer(checked(data['rule']), tuple(map(checked, data['sources'])),
                         checked(data['table']), tuple(map(checked, data['books'])), 27)
    features = scope['features_v3'](key['plaintext'], 27)
    return {'status': 'A27 v3', 'accepted': scope['accepts_v3'](features, rule, 27),
            'features': features}


def scheduled(args, packet, handoff, end):
    source = packet if args.rank_packet is None else read_packet(args.rank_packet)
    require(all(len(body) >= args.depth for body in source['ciphertext']), 'Insufficient opening cells')
    labels = {}
    glyphs = [[labels.setdefault(g, len(labels)) for g in row[:24]][:args.depth]
              for row in source['ciphertext']]
    if args.eye_admission:
        require(glyphs == [row[:args.depth] for row in handoff['canonical_openings']],
                'Eye packet opening differs from the committed handoff')
    census = Census(glyphs, handoff['rankings'][args.prior], end)
    insert = None if args.insert is None else read(args.insert)
    if insert is not None:
        require(type(insert['rank']) is int and insert['rank'] >= 1, 'Invalid insertion rank')
        spaces = insert['spaces']
        require(len(spaces) == 9 and all(row == sorted(set(row)) and
                integers(row, len(row), args.depth) for row in spaces), 'Invalid practice insertion')
        masks = [sum(1 << t for t in row) for row in spaces]
        original = census.rank(masks)
        require(original is not None, 'Practice insertion must survive the frozen generator')
    for rank in range(args.first, args.limit + 1):
        end()
        if insert and rank == insert['rank']:
            native, row_masks = original, masks
            score = census.score(masks)
        else:
            native = rank - int(bool(insert and rank > insert['rank']))
            if insert and native >= original:
                native += 1
            try:
                score, row_masks = census.unrank(native)
            except IndexError as error:
                raise ValueError(f'Rank {rank} exceeds the requested generator stream') from error
        yield dict(rank=rank, native_rank=native, depth=args.depth, score=score,
                   spaces=[list(members(mask)) for mask in row_masks],
                   cross_body_letter_equalities=forced_equalities(glyphs, row_masks))


class Interrupted(Exception):
    pass


def terminate(_signum, _frame):
    raise Interrupted('Runner interrupted')


def child_environment(folder):
    env = dict(os.environ)
    env.update({key: '1' for key in THREAD_ENV})
    env.update(TMPDIR=str(folder), TMP=str(folder), TEMP=str(folder),
               XDG_CACHE_HOME=str(folder), PYTHONPYCACHEPREFIX=str(folder),
               PYTHONDONTWRITEBYTECODE='1', LONGJOB_WORKERS='1')
    return env


def run_reader(command, folder, lock, checkpoint, end):
    """Wait for one owned reader and collect kernel CPU times."""
    with (folder / 'reader.log').open('wb') as log:
        process = subprocess.Popen(command, cwd=folder, env=child_environment(folder),
                                   stdin=subprocess.DEVNULL, stdout=log, stderr=log,
                                   pass_fds=(lock.fileno(),))
        began = awake()
        try:
            while True:
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                if pid:
                    process.returncode = os.waitstatus_to_exitcode(status)
                    return process.returncode, usage.ru_utime + usage.ru_stime
                end()
                if awake() - began > 540:
                    raise Interrupted('Reader exceeded the 540-second awake watchdog')
                checkpoint()
                time.sleep(0.2)
        finally:
            if process.returncode is None:
                process.kill()
                process.wait()


def verdict(config, packet, guess, folder, exit_code, cpu, cap):
    key_path = folder / 'key.json'
    status_path = folder / 'verdict.json'
    if exit_code in (-signal.SIGPROF, -signal.SIGXCPU) or (
            exit_code == -signal.SIGKILL and cpu >= cap - 0.05):
        return {'verdict': 'capped', 'cpu_seconds': cpu, 'source': 'hard_cpu_limit'}
    if exit_code not in (None, 0):
        raise RuntimeError(f'Reader failed with exit {exit_code}; see {folder / "reader.log"}')
    replied = read(status_path)
    disposition = config.get('reader_status_aliases', {}).get(replied['status'], replied['status'])
    require(disposition in {'refuted', 'read', 'capped'}, 'Unknown reader verdict')
    if cpu is None:
        cpu = replied.get('cpu_seconds')
    row = dict(verdict=disposition, cpu_seconds=cpu, source='reader')
    if disposition == 'read':
        key = read(key_path)
        verify_key(packet, guess, key)
        row.update(key=key, readability=readability(config, packet, key))
    else:
        require(not key_path.exists() or key_path.stat().st_size == 0,
                'A refuted or capped verdict returned a key')
    return row


def hash_fields(row):
    record = {field: row[field] for field in ('rank', 'guess_sha256', 'verdict')}
    if row['verdict'] == 'read':
        record['key_sha256'] = sha256(encode_json(row['key'])).hexdigest()
        record['readable'] = row['readability']['accepted']
    return record


def authorize_eye(args, packet, config, descriptor):
    require(packet['kind'] == 'eye' and not args.insert and not args.rank_packet and not args.trial,
            'Eye run cannot use rehearsal overrides')
    require(config['purpose'] == 'eye' and 'separator_row' not in packet and
            not config.get('reader_status_aliases'), 'Eye attempt needs a production reader freeze')
    gate = read(args.eye_admission)
    require(gate.get('owner_gate_passed') is True and gate.get('planted_cases') == 4
            and gate.get('qualified_plants', 0) >= 3 and gate.get('readable_matched_nulls') == 0
            and gate.get('sealed_before_reveal') is True and gate.get('single_eye_run_authorized') is True,
            'Missing successful, sealed owner-gate admission')
    require(gate.get('eye_run') == descriptor, 'Eye launch differs from the authorized settings')


def run(args):
    workers = int(os.environ.get('LONGJOB_WORKERS', '1'))
    require(workers in (1, 2), 'LONGJOB_WORKERS must be 1 or 2')
    require(re.fullmatch(r'[a-z0-9_]+', args.name) and
            (args.trial is None or re.fullmatch(r'[a-z0-9_]+', args.trial)), 'Invalid result name')
    require(1 <= args.cpu_cap <= 480 and args.limit >= 1, 'Invalid CPU cap or rank limit')
    out = path_at_root(f'results/{args.name}/generated')
    if args.trial:
        out = path_at_root(out / args.trial)
    out.mkdir(parents=True, exist_ok=True)
    folder = path_at_root(out / 'active')
    folder.mkdir(exist_ok=True)
    require(folder.parent == out, 'Active directory escaped result ownership')
    for key in THREAD_ENV:
        os.environ[key] = '1'

    def end():
        if args.awake_deadline is not None and awake() >= args.awake_deadline:
            raise Interrupted('Awake deadline reached')

    config = read(args.config)
    packet = read_packet(args.packet)
    descriptor = dict(name=args.name, config_sha256=digest(args.config), packet_sha256=digest(args.packet),
                      prior=args.prior, depth=args.depth, limit=args.limit, cpu_cap=args.cpu_cap,
                      rank_packet_sha256=None if args.rank_packet is None else digest(args.rank_packet),
                      insertion_sha256=None if args.insert is None else digest(args.insert))
    if args.eye_admission:
        authorize_eye(args, packet, config, descriptor)
    else:
        require(config['purpose'] == 'rehearsal' and packet['kind'] in {'practice', 'control', 'toy'},
                'The rehearsal runner only accepts labeled synthetic packets')
        if args.rank_packet:
            require(read(args.rank_packet)['kind'] in {'practice', 'control', 'toy'},
                    'Synthetic runs require a synthetic rank source')
    for relative, expected in config['pins'].items():
        pin(path_at_root(relative), expected)
    handoff = read(path_at_root(config['handoff']))
    command = [arg.format(root=ROOT, python=sys.executable) for arg in config['reader']]
    require(command and Path(command[0]).is_absolute(), 'Reader executable must resolve absolutely')
    launcher = path_at_root(config['launcher'])
    journal, attempts, progress = (out / name for name in
                                  ('VERDICTS.jsonl', 'ATTEMPTS.jsonl', 'PROGRESS.json'))
    candidates_path, finish, identity = (out / name for name in
                                         ('CANDIDATES.json', 'RESULT.json', 'RUN.json'))
    inflight = folder / 'attempt.json'
    counts, candidates, stream_hash = Counter(), [], sha256()
    done = 0
    next_checkpoint = 0

    def checkpoint(force=False, active_rank=None, status='running'):
        nonlocal next_checkpoint
        if force or awake() >= next_checkpoint:
            state = dict(status=status, utc=utc(), finished=done, remaining=args.limit - done,
                         next_rank=done + 1, active_rank=active_rank, workers_available=workers,
                         reader_workers=1, counts=dict(counts), verdict_stream_sha256=stream_hash.hexdigest(),
                         readable=sum(row['readability']['accepted'] for row in candidates))
            atomic(progress, state)
            next_checkpoint = awake() + HEARTBEAT_SECONDS
            return state

    def collect(row):
        nonlocal done
        require(row['rank'] == done + 1, 'Journal ranks are not consecutive')
        stream_hash.update(encode_json(hash_fields(row)))
        counts[row['verdict']] += 1
        if row['verdict'] == 'read':
            candidates.append(row)
        done += 1

    with (out / 'run.lock').open('a+b') as lock:
        while True:
            end()
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                time.sleep(0.5)
        if identity.exists():
            require(read(identity) == descriptor, 'Resume settings differ from the recorded run')
        else:
            atomic(identity, descriptor)
        if journal.exists():
            with journal.open('r+b') as stream:
                while line := stream.readline():
                    if not line.endswith(b'\n'):
                        stream.truncate(stream.tell() - len(line))
                        os.fsync(stream.fileno())
                        break
                    collect(json.loads(line))
        require(done <= args.limit, 'Journal exceeds the frozen stream')
        atomic(candidates_path, candidates)
        checkpoint(force=True)
        args.first = done + 1

        try:
            for guess in scheduled(args, packet, handoff, end):
                rank = guess['rank']
                guess_sha = sha256(encode_json(guess)).hexdigest()
                attempt = dict(rank=rank, guess_sha256=guess_sha)
                row = None
                status_path, key_path = folder / 'verdict.json', folder / 'key.json'
                if inflight.exists() and read(inflight) == attempt and status_path.exists():
                    try:
                        # An interrupted controller may leave a complete reader reply.
                        read(status_path)
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        pass
                    else:
                        row = verdict(config, packet, guess, folder, None, None, args.cpu_cap)
                        row['recovered_without_relaunch'] = True
                if row is None:
                    for path in (status_path, key_path):
                        path.unlink(missing_ok=True)
                    atomic(folder / 'guess.json', guess)
                    atomic(inflight, attempt)
                    append(attempts, {**attempt, 'utc': utc()})
                    checkpoint(active_rank=rank)
                    invocation = [str(launcher), str(MEMORY_BYTES), str(args.cpu_cap), *command,
                                  '--packet', str(args.packet), '--guess', str(folder / 'guess.json'),
                                  '--cpu-cap', str(args.cpu_cap), '--verdict', str(status_path),
                                  '--key', str(key_path)]
                    code, cpu = run_reader(invocation, folder, lock,
                                           lambda: checkpoint(active_rank=rank), end)
                    row = verdict(config, packet, guess, folder, code, cpu, args.cpu_cap)
                row.update(attempt, utc=utc())
                append(journal, row)
                collect(row)
                if row['verdict'] == 'read':
                    atomic(candidates_path, candidates)
                checkpoint()
            result = checkpoint(force=True, status='complete')
            atomic(finish, {**result, 'run': descriptor})
        except Interrupted:
            checkpoint(force=True, status='interrupted')
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, type=path_at_root)
    parser.add_argument('--name', required=True)
    parser.add_argument('--trial')
    parser.add_argument('--packet', required=True, type=path_at_root)
    parser.add_argument('--rank-packet', type=path_at_root)
    parser.add_argument('--insert', type=path_at_root)
    parser.add_argument('--prior', required=True, choices=('EN12', 'FI12', 'FI16'))
    parser.add_argument('--depth', required=True, type=int, choices=(4, 12, 18, 24))
    parser.add_argument('--limit', required=True, type=int, help='inclusive one-based last rank')
    parser.add_argument('--cpu-cap', required=True, type=int)
    parser.add_argument('--awake-deadline', type=float)
    parser.add_argument('--eye-admission', type=path_at_root)
    signal.signal(signal.SIGTERM, terminate)
    signal.signal(signal.SIGINT, terminate)
    try:
        run(parser.parse_args())
    except Interrupted as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(75) from None


if __name__ == '__main__':
    main()
