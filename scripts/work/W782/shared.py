"""W782 input adapter. Run with python3 -B from the repository root."""
from pathlib import Path
import hashlib
import json
import random
import re
import sys
import types
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W782'
GEN = ROOT / 'generated/work_W782'
for folder in (GEN, OUT):
    folder.mkdir(exist_ok=True, parents=True)


def load(job, name):
    # W756 normally copies public files to its own generated directory on import.
    # Redirect writes locally and refresh its named input copies even on reruns.
    path = ROOT / f'scripts/work/W{job}/{name}.py'
    code = path.read_text()
    if name == 'w756lib':
        code = code.replace('generated/work_W756', 'generated/work_W782')
        code = code.replace('if not dst.exists():',
                            'if not dst.exists() or dst.read_bytes() != (ROOT / src).read_bytes():')
    # Only the unused linear algebra routines require NumPy.
    if job in (720, 721):
        code = code.replace('import numpy as np\n', '')
    m = types.ModuleType(name)
    m.__file__ = str(path)
    sys.modules[name] = m
    exec(compile(code, str(path), 'exec'), m.__dict__)
    return m


original_path = sys.path.copy()
base = load(720, 'w720lib')
sd = load(721, 'w721lib')
L = load(756, 'w756lib')
plants = load(756, 'plants')
sys.path[:] = original_path  # W756 prepends W720 and W721 on import
assert L.GEN == GEN
split = {s['cid']: s for s in json.loads((ROOT / 'results/work/W756/split.json').read_text())
         if s['split_ok']}
IDS = (6, 7, 12, 13, 20, 21, 22, 23, 38, 39, 46, 47)
assert tuple(split) == IDS
MOD = 2147483647


def rng(*parts):
    return random.Random('/'.join(map(str, (782,) + parts)))


def digest(x):
    return hashlib.sha256(x).hexdigest()


def save(name, obj):
    data = json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '\n'
    assert len(data.encode()) < 2**20
    (OUT / (name + '.json')).write_text(data)


def book(lang='FI30'):
    txt = base.book(lang)
    a = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if lang == 'FI30' else '') + ' '
    file = 'finnish_pg7000' if lang == 'FI30' else 'english_pg5186'
    raw = (ROOT / f'data/reference_texts/kalevala_{file}.txt').read_text(encoding='utf-8')
    assert txt == re.sub('[^' + a[:-1] + ']+', ' ', unicodedata.normalize('NFC', raw).upper()).strip()
    assert a == base.ALPHA[lang]
    return bytes(a.index(ch) for ch in txt)


def validate_deal():
    ref = json.loads((ROOT / 'results/work/W671/deck.json').read_text())
    assert len(ref['j']) == len(ref['raw_draws']) == 82
    for d, (j, z) in enumerate(zip(ref['j'], ref['raw_draws']), 1):
        assert z == 234899046 * pow(16807, d, MOD) % MOD
        assert j == (2 * z * (83 - d) + MOD) // (2 * MOD)
    for n, nm, stop in ((9, 'D9', 1465118639), (82, 'D', 278659395), (83, 'D', 1914101305)):
        deck, s = L.check_stream(83, n, 234899046)
        assert s == stop and deck == list(base.decks()[nm]) == sd.decks()[nm]
        assert deck[74:] == ref['c0_by_id'] == base.C0
        if n >= 82:
            assert deck == ref['deck']


def cell(cid, decks=None):
    c = L.Cell(cid, decks)
    assert c.label() == split[cid]['label']
    assert c.C == [i if c.crule == 'id' else 82*i//30 for i in range(30)]
    return c


def packets():
    w = L.eye_wires()
    assert all(0 <= g < 83 for wire in w for g in wire)
    groups = []
    for c in range(1, max(map(len, w))):
        node = {}
        for i, wire in enumerate(w):
            if c < len(wire):
                node.setdefault(tuple(wire[1:c]), {}).setdefault(wire[c], []).append(i)
        groups.extend((c, list(branch.values())) for branch in node.values() if len(branch) > 1)
    assert groups == [(3, [[0, 1, 2], [3, 4, 5, 6, 7, 8]]),
                      (6, [[3], [4, 6, 7, 8], [5]]), (10, [[4], [6, 7, 8]]),
                      (21, [[6], [7], [8]]), (25, [[0], [1], [2]])]
    for i in range(8):
        p = list(range(83))
        rng('body', i).shuffle(p)
        yield 'R'+str(i), [[z[0]] + [p[g] for g in z[1:]] for z in w], base.decks()
    for i in range(8):
        p = list(range(74))
        rng('head', i).shuffle(p)
        yield 'H'+str(i), w, {n: tuple(b[j] for j in p) + b[74:] for n, b in base.decks().items()}
    yield 'eyes', w, base.decks()


def traces(c, w):
    f = c.frame
    if w[0][f] == (w[0][2] if f == 3 else c.B[0]):
        assert all(z[f] == c.B[0] for z in w) and f == 1
        return None, None
    ys = [base.index_seq(c.B, z[f:], z[2] if f == 3 else c.B[0]) for z in w]
    for z, seq in zip(w, ys):
        assert sd.y_sd(c.B, z, f) == (seq, None)
        assert sd.enc_sd(c.B, seq, f, z[:f]) == z
    # Split replay: group by SD history and look up inverse rows, then by
    # raw history and actually emit each possible column on the physical deck.
    events = []
    for t in range(max(map(len, ys))):
        ranks, raw = {}, {}
        for i, y in enumerate(ys):
            if len(y) > t:
                ranks.setdefault(tuple(y[:t]), []).append(i)
                raw.setdefault(tuple(w[i][f:f+t]), []).append(i)
        assert list(ranks.values()) == list(raw.values())
        for ps in ranks.values():
            Y = {ys[i][t] for i in ps}
            if len(Y) == 1 and t:
                continue
            got = [r for r in range(30 + (not t)) if all(c.D[r][v] >= 0 for v in Y)]
            g = w[ps[0]][f+t-1] if f+t > 1 else c.B[0]
            kept = [v for v in c.B if v != g]
            target = {w[i][f+t] for i in ps}
            assert got == [r for r, q in enumerate(c.Q) if (r < 30 or not t)
                           and target <= {kept[q[j]] for j in c.C}]
            events.append([t, len(Y), len(got)])
    return ys, events
