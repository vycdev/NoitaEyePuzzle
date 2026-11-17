"""Frozen packet and certificate helpers for the synthetic Noita puzzle."""
import datetime as dt
import hashlib
import json
import os
import shutil
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BULK = ROOT / 'generated/lb1394'
RECEIPTS = ROOT / 'results/longbudget_1394_20261117'
ASSETS = BULK / 'assets'
GIB = 1 << 30
NAMES = 29
ALPHABET = 27
READERS = tuple(NAMES * x // ALPHABET for x in range(ALPHABET))
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PREFIXES = (43, 45, 51, 44, 59, 54, 52, 52, 49)
FLOOR = -2.46
TERMINAL = {'CAPPED', 'ALL', 'UNSAT', 'BEAM_EXHAUSTED'}


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def load(path):
    return json.loads(path.read_text())


def write(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    with temporary.open('w') as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def pin(path):
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                bytes=path.stat().st_size, sha256=digest)


def verify_pin(expected, path=None):
    path = ROOT / expected['path'] if path is None else path
    actual = pin(path)
    if any(actual[field] != expected[field] for field in ('bytes', 'sha256')):
        raise ValueError(f'Hash or size mismatch: {path}')
    return actual


def rows(path):
    if path.exists():
        with path.open() as stream:
            yield from map(json.loads, stream)


def free_disk():
    free = shutil.disk_usage(ROOT).free
    if free < 6 * GIB:
        raise RuntimeError(f'Free disk below 6 GiB: {free} bytes')
    return free


def setup_environment():
    for variable in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[variable] = str(BULK / 'tmp')
    os.environ['XDG_CACHE_HOME'] = str(BULK / 'cache')
    for variable in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                     'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        os.environ[variable] = '1'


def prefix_graph(ciphertext, crib):
    # Same traversal and numbering as ln1350_run.prefix and the 1389 generator.
    ids = {(): 0}
    edges, observations = [], []
    for ct, known, size in zip(ciphertext, crib, PREFIXES, strict=True):
        prefix = ()
        for i, x in enumerate(known[:size]):
            observations.append((ids[prefix], READERS[x], ct[i]))
            if i + 1 == size:
                break
            extended = prefix + (x,)
            if extended not in ids:
                ids[extended] = len(ids)
                edges.append((ids[prefix], ids[extended], x))
            prefix = extended
    return len(ids), edges, observations


def validate_framing(ciphertext, crib):
    if tuple(map(len, ciphertext)) != LENGTHS or tuple(map(len, crib)) != LENGTHS:
        raise ValueError('Framing differs from the nine frozen message lengths')
    for ct, cr, size in zip(ciphertext, crib, PREFIXES, strict=True):
        if not all(0 <= x < NAMES for x in ct):
            raise ValueError('Ciphertext card out of range')
        if not all(0 <= x < ALPHABET for x in cr[:size]) or any(x != -1 for x in cr[size:]):
            raise ValueError('Crib differs from the frozen 449-position prefix mask')


def parse_packet(path):
    tokens = iter(path.read_text().split())

    def ints(count):
        return tuple(int(next(tokens)) for _ in range(count))

    if ints(3) != (NAMES, ALPHABET, 4):
        raise ValueError('Unexpected card, alphabet or row support setting')
    budget = float(next(tokens))
    enum_limit, seed, restarts = ints(3)
    names = ints(NAMES)
    moves = [ints(NAMES) for _ in READERS]
    states, edges, observations = ints(3)
    graph = states, [ints(3) for _ in range(edges)], [ints(3) for _ in range(observations)]
    blocked, = ints(1)
    if (enum_limit, restarts, blocked) != (0, 0, 0):
        raise ValueError('Unexpected enumeration limit, restart or blocked key')
    # The binary always supplies the structural identity. Older packets leave
    # its serialized row blank, while 1389 writes it explicitly.
    if (names != (-1,) * NAMES or moves[0] not in (names, tuple(range(NAMES))) or
            moves[1:] != [names] * (ALPHABET - 1)):
        raise ValueError('Unexpected supplied deck names or move rows')
    messages, = ints(1)
    ciphertext, crib = [], []
    for _ in range(messages):
        length, = ints(1)
        ciphertext.append(ints(length))
        crib.append(ints(length))
    validate_framing(ciphertext, crib)
    if graph != prefix_graph(ciphertext, crib):
        raise ValueError('Packet constraint graph differs from the frozen prefix builder')
    lm, keep, bank, score, beam, truth, expansions, experiment = tokens
    if (keep, bank, beam, truth, expansions, experiment) != ('0', '-', '20000', '-', '0', 'frequent'):
        raise ValueError('Unexpected 1378 search options')
    language = Path(lm).stem.removeprefix('lm_')
    if language not in ('en', 'fi') or Path(score).name != f'S_{language}.bin':
        raise ValueError('Unexpected language table names')
    return dict(ciphertext=ciphertext, crib=crib, language=language, budget=budget, seed=seed)


def evaluate_witness(witness, packet):
    text, deck, moves = (witness[x] for x in ('plaintext', 'q', 'T'))
    identity = list(range(NAMES))
    if len(moves) != ALPHABET or list(moves[0]) != identity or sorted(deck) != identity:
        raise ValueError('Illegal deck or structural move row')
    push = []
    for x, row in enumerate(moves):
        if sorted(row) != identity:
            raise ValueError('Move row is not a permutation')
        remaining = set(identity)
        cycles = 0
        while remaining:
            site = next(iter(remaining))
            while site in remaining:
                remaining.remove(site)
                site = row[site]
            cycles += 1
        if NAMES - cycles not in (0, 2) or any((row[r] + 1) % NAMES == READERS[x] for r in READERS):
            raise ValueError('Move violates the L1249 row or reader rule')
        pull = [(site + 1) % NAMES for site in row]
        push.append([pull.index(site) for site in identity])

    for body, ct, known in zip(text, packet['ciphertext'], packet['crib'], strict=True):
        cards = list(deck)
        sites = [cards.index(card) for card in identity]
        for x, card, crib in zip(body, ct, known, strict=True):
            if not 0 <= x < ALPHABET or (crib != -1 and x != crib):
                raise ValueError('Witness does not reproduce the crib')
            read = READERS[x]
            if cards[read] != card or sites.index(read) != card:
                raise ValueError('Witness does not re-encrypt the supplied ciphertext')
            cards = [cards[(site + 1) % NAMES] for site in moves[x]]
            sites = [push[x][site] for site in sites]
    return bytes(x for body in text for x in body)


def render_runtime(source, target, budget, language, *, enum_limit=0):
    lines = source.read_text().splitlines()
    header = lines[0].split()
    header[3:5] = str(budget), str(enum_limit)
    lines[0] = ' '.join(header)
    lines[-6] = str((ASSETS / f'lm_{language}.bin').relative_to(ROOT))
    lines[-3] = str((ASSETS / f'S_{language}.bin').relative_to(ROOT))
    target.write_text('\n'.join(lines) + '\n')


def select_r2(candidates):
    """Input is top 20 in descending S and encounter order on ties."""
    if not candidates:
        return None
    texts = [text for _, text in candidates]
    consensus = bytes(Counter(column).most_common(1)[0][0] for column in zip(*texts, strict=True))

    def distance(left, right):
        return sum(x != y for x, y in zip(left, right, strict=True))

    chosen, text = min(candidates, key=lambda candidate: distance(candidate[1], consensus))
    if chosen['old4'] >= FLOOR and all(distance(text, other) <= len(text) * .02 for other in texts):
        return chosen
    return None
