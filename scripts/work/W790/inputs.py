"""Public inputs and independent arithmetic checks for W790, run from repository root."""
import hashlib
import json
import random
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GEN = ROOT / 'generated/work_W790'
OUT = ROOT / 'results/work/W790'
for directory in GEN, OUT:
    directory.mkdir(exist_ok=True, parents=True)


def load(job, name):
    """As in W782, import the old code without its unrelated writes or optional linear algebra."""
    path = HERE.parent / f'W{job}/{name}.py'
    code = path.read_text().replace('import numpy as np\n', '')
    if name == 'w756lib':
        code = code.replace('generated/work_W756', 'generated/work_W790')
        code = code[:code.index('    for src in (')] + code[code.index('\nGEN.mkdir'):]
    mod = types.ModuleType(name)
    sys.modules[name] = mod
    mod.__file__ = str(path)
    exec(compile(code, str(path), 'exec'), mod.__dict__)
    return mod


old = sys.path.copy()
base = load(720, 'w720lib')
sd = load(721, 'w721lib')
L = load(756, 'w756lib')
plants = load(756, 'plants')
eyes = load(756, 'eyes')
sys.path[:] = old
assert L.GEN == GEN
split = {s['cid']: s for s in json.loads((ROOT / 'results/work/W756/split.json').read_text())
         if s['split_ok']}
IDS = tuple(split)
assert IDS == (6, 7, 12, 13, 20, 21, 22, 23, 38, 39, 46, 47)
P = 2147483647


def rng(*parts):
    return random.Random('/'.join(map(str, (790,) + parts)))


def digest(x):
    return hashlib.sha256(x).hexdigest()


def save(name, value):
    data = json.dumps(value, separators=(',', ':'), sort_keys=True) + '\n'
    assert len(data.encode()) < 2**20
    (OUT / (name + '.json')).write_text(data)


def prepare(real=False):
    paths = ['results/work/W671/deck.json', 'data/reference_texts/kalevala_finnish_pg7000.txt']
    if real:
        paths += ['data/derived/messages.json', 'data/derived/trigrams.csv']
    for path in paths:
        (L.IN / Path(path).name).write_bytes((ROOT / path).read_bytes())
    ref = json.loads((L.IN / 'deck.json').read_text())
    deck = list(range(83))
    for i in range(82):
        state = 234899046 * pow(16807, i + 1, P) % P
        j = (2 * state * (82-i) + P) // (2*P)
        assert j == ref['j'][i] and state == ref['raw_draws'][i]
        deck[82-i], deck[j] = deck[j], deck[82-i]
        if i in (8, 81):
            token, stop = base.STARTS[int(i == 81)]
            assert stop == state and deck[74:] == base.C0 == ref['c0_by_id']
            assert deck == list(base.decks()[token]) == sd.decks()[token]
    assert deck == ref['deck'] and state*16807 % P == base.SINGLE


def cell(cid, decks=None):
    c = L.Cell(cid, decks)
    assert c.label() == split[cid]['label']
    # Rebuild forward emitters independently of the inverse column test.
    start = base.STARTS[c.start][1]
    direct = [[-1]*82 for _ in range(31)]
    for r in range(31):
        a = list(range(82))
        for j in range(81, 0, -1):
            s = start * pow(16807, 81*r + 82-j, P) % P
            u = (2*j*s+P)//(2*P)
            a[j], a[u] = a[u], a[j]
        for x in range(30):
            col = x if c.crule == 'id' else x*82//30
            y = a[col] if c.orient == 'row' else a.index(col)
            direct[r][y] = x
    assert direct == c.D
    return c


def packets():
    w = L.eye_wires()
    assert [len(v)-1 for v in w] == [98, 102, 117, 101, 136, 123, 118, 119, 113]
    for i, t in ((0, 25), (6, 21)):
        assert len({tuple(v[1:t]) for v in w[i:i+3]}) == 1
        assert len({v[t] for v in w[i:i+3]}) == 3
    for i in range(8):
        p = list(range(83))
        rng('body', i).shuffle(p)
        yield 'R'+str(i), [[z[0]] + [p[g] for g in z[1:]] for z in w], base.decks()
    for i in range(8):
        p = list(range(74))
        rng('head', i).shuffle(p)
        yield 'H'+str(i), w, {n: tuple(b[j] for j in p) + b[74:] for n, b in base.decks().items()}
    yield 'eyes', w, base.decks()


def traces(c, wires):
    # A relabelled c2 is retained as the actual predecessor by SD.
    f = c.frame
    if any(w[f] == (w[2] if f == 3 else c.B[0]) for w in wires):
        assert f == 1 and all(w[f] == c.B[0] for w in wires)
        return None, []
    ys = [base.index_seq(c.B, w[f:], w[2] if f == 3 else c.B[0]) for w in wires]
    for w, y in zip(wires, ys):
        assert sd.y_sd(c.B, w, f) == (y, None)
        assert sd.enc_sd(c.B, y, f, w[:f]) == w
    ok, events = eyes.split_check_table(c, ys)
    ok2, failure = eyes.split_check_physical(c, wires)
    assert ok == ok2 and (ok or failure[0] == events[-1]['t'])
    return ys, [[e['t'], e['nvals'], len(e['rows'])] for e in events]


def replay(c, wires, first, perm, expected=None):
    assert 0 <= first <= 30 and sorted(perm) == list(range(30))
    for i, w in enumerate(wires):
        js, bad = L.decode_forward(c, w, first, perm, c.tape)
        assert bad is None and (expected is None or js == expected[i])
        assert L.encode_wire(c, w[:c.frame], first, perm, c.tape, js) == w
