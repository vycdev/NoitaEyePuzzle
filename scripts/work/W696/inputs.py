"""Reproduce supplied tables and public inputs without running old experiments."""
from pathlib import Path
import hashlib
import json
import random
import re
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W696'
sys.path[:0] = [str(ROOT / 'scripts/work' / w) for w in ('W675', 'W685')]
import legal
import replay
import screen
import timing
import w685lib as lib
import partB

D = screen.D
BOOKS = {27: 'english_pg5186', 30: 'finnish_pg7000'}
LABELS = ['abc_last', 'abc_first', 'freq_last', 'freq_first']


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(file, obj):
    raw = json.dumps(obj, ensure_ascii=False, indent=1).encode() + b'\n'
    assert len(raw) < 1 << 20
    (OUT / file).write_bytes(raw)


def deal():
    obj = json.loads((ROOT / 'results/work/W671/deck.json').read_text())
    p = 2 ** 31 - 1
    assert (obj['p'], obj['initial_state'], obj['multiplier']) == (p, 234899046, 16807)
    a = list(range(83))
    for t in range(1, 83):
        s = 234899046 * pow(16807, t, p) % p
        i = 83 - t
        j = (2 * i * s + p) // (2 * p)
        assert obj['raw_draws'][t-1] == s and obj['j'][t-1] == j
        a[i], a[j] = a[j], a[i]
        if t == 9:
            assert a[-9:] == obj['c0_by_id']
    assert s == obj['state_after_shuffle'] == 278659395
    assert a == obj['deck'] == replay.D == list(D) == lib.seeded_deck()[0]
    assert a[74:] == obj['c0_by_id'] == lib.DEALT
    return digest(D)


def panels():
    data, js = screen.messages()
    other, csv = replay.inputs()
    assert data == list(map(bytes, other))
    assert [len(row)-1 for row in data] == lib.BODY_LENS
    assert bytes(row[0] for row in data) == D[74:]
    return (data[0][1:49], data[6][1:49]), dict(json=js, csv=csv)


def alphabets(n):
    abc = lib.alphabet('EN' if n == 27 else 'FI').strip()
    freq = timing.FREQ[n == 30]
    assert ' ' + freq == (partB.EN_RANK if n == 27 else partB.FI_RANK)
    assert sorted(abc) == sorted(freq)
    result = [s for order in [abc, freq] for s in [order+' ', ' '+order]]
    assert result[:2] == [s for s in screen.BOOKS if len(s) == n]
    return result


def source(n):
    path = ROOT / f'data/reference_texts/kalevala_{BOOKS[n]}.txt'
    raw = path.read_bytes()
    chars = alphabets(n)[0]
    text = lib.normalize_text(path, 'EN' if n == 27 else 'FI')
    assert text == re.sub('[^' + chars[:-1] + ']+', ' ', raw.decode().upper()).strip()
    codes = bytes(chars.index(c) for c in text)
    return codes, dict(chars=len(codes), raw_sha256=digest(raw),
                       normalized_sha256=digest(text.encode()))


def namings(n, read):
    names = alphabets(n)
    return [bytes(read[name.index(c)] for c in names[0]) for name in names]


class Bank:
    """Q and the supplied gathers. r is a slot and a is a source character code."""
    def __init__(self, read, Q, actions):
        self.n, self.m = len(read), len(Q)
        self.read = bytes(read)
        self.Q = bytes(Q)
        self.IQ = screen.inverse(self.Q)
        assert len(set(read)) == self.n and sorted(Q) == list(range(self.m))
        self.acts = sorted(set(map(bytes, actions)))
        self.cuts = {}
        self.inv = {}
        for q in self.acts:
            k = self.IQ[q[0]]
            assert all(q[j] == Q[(j+k) % self.m] for j in range(self.m))
            self.cuts[k] = q
            self.inv[k] = screen.inverse(q).ljust(256, b'\0')
        assert len(self.cuts) == len(self.acts)
        self.allowed = {r: {k for k in self.cuts if (self.IQ[r]-k) % self.m not in read}
                        for r in read}
        self.direct = [lib.domains(read, self.acts, safe) for safe in [False, True]]
        for r in read:
            assert {self.cuts[k] for k in self.allowed[r]} == {
                self.acts[j] for j in self.direct[1][r]}


def banks():
    audit = replay.schedules()
    banks = {}
    counts = Counter()
    h = hashlib.sha256()
    for name in screen.SCHEDULES:
        other_name, jump = next(audit)  # schedule closes over the live iterator
        assert name == other_name
        for n in BOOKS:
            for mixed in (False, True):
                for half in (False, True):
                    tag = '_'.join([name, str(n), 'mix' if mixed else 'plain',
                                    'cuthalf' if half else 'cutall'])
                    both = []
                    for state in (None, jump):
                        draw = legal.Draws(name, state)
                        read, base = legal.shared(draw, n, 1, mixed)
                        assert len(set(base)) == 1
                        acts = legal.hybrid(draw, read, base[0], 'cut', half)
                        both.append((read, base[0], acts, draw.used, draw.rej))
                    assert both[0] == both[1]
                    b = Bank(read, base[0], acts)
                    assert all(q in b.acts and q.index(r) not in read for r, q in zip(read, acts))
                    banks[tag] = b
                    counts['generated'] += n
                    counts['distinct_within_tag'] += len(b.acts)
                    counts['entries_checked'] += n * 83
                    counts['safe_pairs'] += sum(map(len, b.allowed.values()))
                    h.update(tag.encode() + read + b.Q + b''.join(acts))
    assert len(banks) == 136
    return banks, dict(counts, tags=len(banks), generated_sha256=h.hexdigest(),
                       distinct=len({(b.read, tuple(b.acts)) for b in banks.values()}))


def selected(banks):
    raw = (ROOT / 'results/work/W685/partB.json').read_bytes()
    rows = json.loads(raw)
    old = (ROOT / 'results/work/W675/trie.txt').read_text().splitlines()[1:]
    assert len(old) == len(rows) == 282
    caps = [r for r in rows if '_cut' in r['tag'] and r['C2'] == 'cap' and r['w675']=='open']
    assert len(caps) == 129
    kept = [r for r in caps if r['deck']=='D' and r['frame']=='skip']
    assert len(kept) == 62
    for r in kept:
        b = banks[r['tag']]
        assert r['group'] == ('legalNear_safe' if r['safe'] else 'legalNear_any')
        assert (r['readers'], r['actions']) == (b.n, len(b.acts))
        assert round(sum(map(len, b.direct[r['safe']].values())) / b.n, 2) == r['dom_mean']
        f = old[r['idx']].split()
        assert f[:4] == [r['group'], r['tag'], 'D', 'skip'] and f[6] == 'open'
    return kept, dict(rows=len(kept), source_sha256=digest(raw), caps=len(caps),
                      tags=len({r['tag'] for r in kept}), physical=Counter(r['C2p'] for r in kept))


def controls(extra=()):
    rng = random.Random(696)
    slots = [j for j in range(74) if D[j] not in (66, *extra)]
    for _ in range(199):
        values = [D[j] for j in slots]
        rng.shuffle(values)
        d = bytearray(D)
        for j, v in zip(slots, values):
            d[j] = v
        assert sorted(d) == list(range(83)) and d[-9:] == D[-9:]
        assert all(d[D.index(v)] == v for v in (66, *extra))
        yield bytes(d)
