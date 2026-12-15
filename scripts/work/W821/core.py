"""Public inputs, two digit constructions and W790 decision adapters for W821."""
import ast
import hashlib
import io
import json
import random
import subprocess
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GEN = ROOT / 'generated/work_W821'
OUT = ROOT / 'results/work/W821'
SOURCE = HERE.parent / 'W790'


def import790(name):
    path = SOURCE / (name + '.py')
    src = path.read_text().replace('generated/work_W790', 'generated/work_W821')
    src = src.replace('results/work/W790', 'results/work/W821')
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod
    exec(compile(src, str(path), 'exec'), mod.__dict__)
    return mod


old = import790('inputs')
control = import790('controls')
assert old.GEN == old.L.GEN == control.GEN == GEN and old.OUT == OUT
L, base, IDS = old.L, old.base, old.IDS
save, digest = old.save, old.digest
RULES = ('OV', 'O+', 'O-', 'AV', 'A+', 'A-')
CLEAR = ('ZV', 'Z+')
ROUTES = ('rows', 'segments')
keywords = [ast.literal_eval(node.value) for node in ast.parse(
    (HERE.parent / 'W709/w709lib.py').read_text()).body
    if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'KEYWORDS']
assert keywords == [L.KEYS] and len(L.KEYS) == 8


def clock():
    return subprocess.check_output(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], text=True).strip()


def rng(*parts):
    return random.Random('/'.join(map(str, (821,) + parts)))


def prepare(real=False):
    old.prepare(real)
    b = 'kalevala_english_pg5186.txt'
    (L.IN / b).write_bytes((ROOT / 'data/reference_texts' / b).read_bytes())


def keyed(c, word):
    alpha = ''.join(dict.fromkeys(x for x in word+c.alpha if x in c.alpha))
    pi = [alpha.index(x) for x in c.alpha]
    assert pi == c.pi_keyed(word)
    return pi


def use(reg, g, d, rule, A):
    v = reg[g]
    mode, op = rule
    reg[g] = (d if mode == 'O' else (v+d) % A if mode == 'A' else 0)
    return (v if op == 'V' else (d+v) % A if op == '+' else (d-v) % A)


def digits(c, z, rule):
    reg = [0]*len(c.B)
    return [0]+[use(reg, g, c.tape[t], rule, c.A) for t, g in enumerate(z[:-1], 1)]


def historic(c, z, rule):
    # For printed body position i, the use is one clock LATER, i+1.
    # No register array. Select all strictly earlier occurrences of this printed glyph.
    k = [0]
    for i, g in enumerate(z[:-1]):
        hits = [c.tape[h+1] for h in range(i) if z[h] == g]
        v = (sum(hits) if rule[0] == 'A' else
             hits[-1] if hits and rule[0] == 'O' else 0)
        d = c.tape[i+1]
        k.append({'V': v, '+': d+v, '-': d-v}[rule[1]] % c.A)
    return k


def encode(c, head, first, pi, rule, js):
    # Physical SD lists for exact reproduction, including the frame.
    w = list(head)
    reg = [0]*len(c.B)
    for t, j in enumerate(js):
        if t:
            k = use(reg, w[-1], c.tape[t], rule, c.A)
            b = (pi[js[t-1]]+k) % c.A
        else:
            b = first
        prev = c.B[0] if not t and c.frame == 1 else w[-1]
        deck = list(c.B)
        deck.remove(prev)
        w.append(deck[c.Q[b][c.C[j]]])
    return w


def check_path(c, w, ys, rule, ka, kb, first, pi, expected=None):
    """Check all valid letters and the first impossible one in both directions."""
    assert sorted(pi) == list(range(c.A)) and 0 <= first <= c.A
    js = []
    for t, y in enumerate(ys):
        b = first if not t else (pi[js[-1]]+ka[t]) % c.A
        j = c.D[b][y]
        p = c.frame+t
        prev = c.B[0] if p == 1 else w[p-1]
        deck = [g for g in c.B if g != prev]
        b2 = first if not t else (pi[js[-1]]+kb[t]) % c.A
        hits = [i for i, col in enumerate(c.C) if deck[c.Q[b2][col]] == w[p]]
        assert hits == ([] if j < 0 else [j])
        if j < 0:
            break
        js.append(j)
    assert encode(c, w[:c.frame], first, pi, rule, js) == w[:c.frame+len(js)]
    if expected is not None:
        assert js == expected
    return js


def tapes(c, wires, rule):
    left, right = [], []
    prefixes = {}
    for w in wires:
        z = w[c.frame:]
        a = digits(c, z, rule)
        b = historic(c, z, rule)
        assert a == b
        left.append(a)
        right.append(b)
        for t, u in enumerate(a):
            assert prefixes.setdefault(tuple(z[:t]), u) == u
    return left, right


def verify(c, wires, ys, rule, wit, expected=None):
    left, right = tapes(c, wires, rule)
    for i, w in enumerate(wires):
        js = check_path(c, w, ys[i], rule, left[i], right[i], wit[0], wit[1:],
                        None if expected is None else expected[i])
        assert len(js) == len(ys[i])


def fmt(tag, c, ys, ks, preset=()):
    f = io.StringIO()
    print(tag, c.A, len(c.D[0]), 1, len(ys), file=f)
    for row in c.D:
        print(*row, file=f)
    assert len(ys) == len(ks)
    for y, k in zip(ys, ks):
        assert len(y) == len(k) and k[0] == 0
        print(len(y), *y, *k, file=f)
    print(len(preset), *[n for pair in preset for n in pair], file=f)
    return f.getvalue()


def invoke(route, batch):
    # W790 wrapper uses GEN/route and returns witnesses in memory only.
    return control.invoke(route, batch)
