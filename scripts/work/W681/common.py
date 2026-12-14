"""Small shared input and replay routines for W681. Run from repository root."""
import csv
import hashlib
import json
import random
import re
import struct
import sys
import unicodedata
import zlib
from collections import defaultdict
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import tier1_game_seeded_keyword_autokey as old
import tier1_hash_dictionary as dictionary

P, A, S, H = 2147483647, 16807, 234899046, 278659395
N = P - 1
OFF = (0, 1, 2, 9, 26, 29, 73, 74, 81, 82, 83, 2214, 2460, 6068, 6724, 6806)
FOLDS = ('mod', 'low31', 'one')
CRCS = ('BZIP2', 'ISO-HDLC')
ORDERS = ('BE', 'LE')
PARAMS = {p[0]: p for p in dictionary.PARAMS}
ROOT = Path('results/tier1_lore_prefix_cuts_20261015')
OUT = Path('results/work/W681')
BULK = Path('generated/work_W681')
MASK = 0xffffffff


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def u32digest(values):
    return sha(b''.join(struct.pack('<I', x) for x in values))


def save(file, data, compact=False):
    opts = {'separators': (',', ':')} if compact else {'indent': 2}
    encoded = (json.dumps(data, ensure_ascii=False, **opts) + '\n').encode()
    assert len(encoded) < 1048576
    (OUT / file).write_bytes(encoded)


def read_pairs():
    # Project exactly two string fields, without deserializing other fields.
    fields = re.compile(rb'"(word|seed_spelling)"\s*:\s*("(?:[^"\\]|\\.)*")')
    with (ROOT / 'LITERAL_BOOKS.jsonl').open('rb') as f:
        for line in f:
            found = fields.findall(line)
            assert [k for k, _ in found] == [b'word', b'seed_spelling']
            yield tuple(json.loads(s) for _, s in found)


def nfc(s):
    return unicodedata.normalize("NFC", s)


def spellings(pairs):
    # Index = (line - 1)*6 + 3*field + case. Every occurrence survives.
    result = defaultdict(list)
    for i, pair in enumerate(pairs):
        for j, raw in enumerate(pair):
            s = nfc(raw)
            for k, text in enumerate((s, s.lower(), s.upper())):
                result[nfc(text).encode()].append(i * 6 + j * 3 + k)
    return dict(result)


def fold(h):
    return h % P, h & P, 1 + h % N


def both(h):
    return h, int.from_bytes(h.to_bytes(4, 'big'), 'little')


def nulls():
    rng = random.Random(68120261214)
    return [rng.randrange(1, P) for _ in range(99999)]


def compare(targets, draws):
    hits = [[i, x] for i, x in enumerate(draws) if x in targets]
    return dict(coverage_num=len(targets), denominator=N, coverage=len(targets) / N,
                expected=len(draws)*len(targets)/N, null_hits=len(hits),
                null_fraction=len(hits)/len(draws), hits_index0=hits)


# Independent bit convention. Reflect each octet / final remainder if necessary,
# append 32 zeros to the message, XOR the aligned initial register, then reduce
# by long division, eliminating the highest nonzero term each time.
REV = bytes(int(f'{i:08b}'[::-1], 2) for i in range(256))


def polynomial(data, name):
    _, poly, init, reflected, xor, _ = PARAMS[name]
    if reflected:
        data = data.translate(REV)
    v = (int.from_bytes(data, 'big') << 32) ^ (init << (8 * len(data)))
    generator = (1 << 32) | poly
    while v.bit_length() > 32:
        v ^= generator << (v.bit_length() - 33)
    if reflected:
        v = int.from_bytes(v.to_bytes(4, 'little').translate(REV), 'big')
    return v ^ xor


def check_registry(pairs):
    # Check every historical CRC, seed and book against the archived commitment
    # without reading any of them from the JSONL.
    check = next(a for a in json.loads((ROOT / 'MANIFEST.json').read_bytes())['artifacts']
                 if a['path'] == 'LITERAL_BOOKS.jsonl')
    assert len(pairs) == 1176
    rebuilt = bytearray()
    for line, (word, spelling) in enumerate(pairs, 1):
        assert nfc(word).lower() == spelling
        h = polynomial(spelling.encode(), 'BZIP2')
        s = start = 1 + h % N
        pool, cards = list(range(83)), bytearray()
        for size in range(83, 0, -1):
            s = (s * A) % P
            cards.append(pool.pop(int(size * (s * 4.656612875e-10))))
        row = dict(id=f'K{line:04d}', word=word, seed_spelling=spelling,
                   crc_unsigned=h, seed=start, draw_count=83, terminal_state=s,
                   B_bytes_sha256=sha(cards))
        rebuilt.extend((json.dumps(row, separators=(',', ':')) + '\n').encode('ascii'))
    assert check['bytes'] == len(rebuilt) and check['SHA256'] == sha(rebuilt)
    return check


def prior_hashes():
    """Repeat the hash section only of W671, retaining path attribution."""
    paths = defaultdict(list)
    for base in ('noita', 'nolla', 'nolla games', 'eye', 'eyes', 'eye messages',
                 'silmä', 'silmät', 'sampo'):
        for text in (base, base.upper(), base.title()):
            data = text.encode()
            f, d, j = 2166136261, 5381, 0
            for b in data:
                f = ((f ^ b) * 16777619) & MASK
                d = (d * 33 + b) & MASK
                j = (j * 31 + b) & MASK
            for name, h in zip(('ISO-HDLC', 'FNV1a', 'djb2', '31'),
                               (zlib.crc32(data), f, d, j)):
                for conversion, x in zip(('raw', 'low31', 'mod'), (h, h & P, h % P)):
                    paths[x].append((text, name, conversion))
    old_result = json.loads(Path('results/work/W671/provenance.json').read_bytes())['hashes']
    assert len(paths) == old_result['distinct'] == 192
    assert sum(map(len, paths.values())) == old_result['checked'] == 324
    return {x: rows for x, rows in paths.items() if 0 < x < P}


def pm(s):
    # Schrage factorization without a modulo operation.
    q, r = divmod(s, 127773)
    v = 16807*r - 2836*q
    return v if v > 0 else v + 2147483647


def rewind(s):
    # Lift s into a multiple of 16807, then divide. No inverse mod p.
    m = (-s * pow(2147483647, -1, 16807)) % 16807
    return (s + m * 2147483647) // 16807


def predecessors(target, offsets):
    out = {}
    keep = set(offsets)
    x = target
    for d in range(max(offsets) + 1):
        if d in keep:
            out[d] = x
            assert x * pow(A, d, P) % P == target
        x = rewind(x)
    return out


def shuffle(s, size=83, count=None):
    if count is None:
        count = size-1
    deck, log = list(range(size)), []
    for i in range(size-1, size-1-count, -1):
        s = s*A % P
        j = (i*s+P//2)//P
        deck[i], deck[j] = deck[j], deck[i]
        log.append((s, j))
    return deck, log


def independently_shuffle(s, size=83, count=None):
    # Track each label's position instead of the contents of slots.
    if count is None:
        count = size-1
    pos = list(range(size))
    states = []
    for i in range(size-1, size-1-count, -1):
        s = pm(s)
        q, r = divmod(i*s, 2147483647)
        j = q + (2*r >= 2147483647)
        a, b = pos.index(i), pos.index(j)
        pos[a], pos[b] = j, i
        states.append((s, j))
    return sorted(range(size), key=pos.__getitem__), states


def verify_deal():
    messages = json.loads(Path('data/derived/messages.json').read_bytes())['messages']
    names = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3',
             'east4', 'west4', 'east5')
    assert [messages[k]['engine_id'] for k in names] == list(range(9))
    first = [messages[k]['values'][0] for k in names]
    with Path('data/derived/trigrams.csv').open() as f:
        c0 = [r for r in csv.DictReader(f) if r['index'] == '0']
    assert len(c0) == 9 and set(r['message'] for r in c0) == set(names)
    csv_first = {}
    for r in c0:
        k = r['message']
        a, b = messages[k]['rows'][:2]
        digits = f'{a[0]}{a[1]}{b[0]}'
        assert (r['type'], r['row_pair'], r['digits_base5']) == ('up', '0', digits)
        csv_first[k] = int(digits, 5)
        assert csv_first[k] == int(r['value'])
    assert [csv_first[k] for k in names] == first
    s = H
    for _ in range(82):
        s = rewind(s)
    assert s == S
    full, trace = shuffle(S)
    prefix, short = shuffle(S, count=9)
    assert independently_shuffle(s) == (full, trace)
    assert independently_shuffle(s, count=9) == (prefix, short)
    assert short == trace[:9] and full[74:] == prefix[74:] == first
    assert trace[-1][0] == H
    return dict(first=first, S=s, after9=short[-1][0], H=H, D9=prefix,
                D=full, post_advance_and_index=trace)


def replay(seed, d, target):
    """Check all nominal setup shuffles, then all 82 swaps of a fresh deck."""
    assert 0 < seed < P
    s, setups = seed, []
    if d and d % 82 == 0:
        setups = [(83, 82)] * (d//82)
    elif d in (26, 29, 73, 81):
        setups = [(d+1, d)]
    elif d in (74, 83):
        # Removal sampler including final singleton. Last index necessarily 0.
        pool = list(range(d))
        for size in range(d, 0, -1):
            x = A*s % P
            s = pm(s)
            assert s == x
            pool.pop(size*s//P)
    elif d:
        setups = [(83, d)]
    for size, steps in setups:
        deck, log = shuffle(s, size, steps)
        assert independently_shuffle(s, size, steps) == (deck, log)
        s = log[-1][0]
    assert s == target == seed*pow(A, d, P) % P
    assert shuffle(target) == independently_shuffle(s)
    return len(setups)
