"""SD inputs, literal law and two physical checks. Run with python3 -B."""
import json
import random
import sys
import types
from pathlib import Path
from functools import lru_cache

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
# Reuse W790's side-effect limited W756 loader, with all I/O local to this job.
src = HERE.parent / 'W790/inputs.py'
I = types.ModuleType('w790_inputs')
I.__file__ = str(src)
exec(compile(src.read_text().replace('work_W790','work_W826').replace(
    'results/work/W790','results/work/W826'), str(src), 'exec'), I.__dict__)
L, base, sd, eyes, plants = I.L, I.base, I.sd, I.eyes, I.plants
save, OUT, GEN = I.save, I.OUT, I.GEN
assert GEN == ROOT/'generated/work_W826' and OUT == ROOT/'results/work/W826'
assert L.KEYS == I.load(709, 'w709lib').KEYWORDS
spec = json.loads((ROOT/'results/work/W756/split.json').read_text())
DEPTHS = (2,3,4)
LENGTHS = (98,102,117,101,136,123,118,119,113)
def rng(*path):
    return random.Random('/'.join(map(str, (826,)+path)))
I.rng = rng


def prepare(real=False):
    I.prepare(real)
    en = 'kalevala_english_pg5186.txt'
    (L.IN/en).write_bytes((ROOT/'data/reference_texts'/en).read_bytes())


@lru_cache(None)
def original(cid):
    c = L.Cell(cid)
    assert c.label() == spec[cid]['label']
    # As in W790, jump directly to every draw and build a forward row list.
    P = 2147483647
    start = (1465118639,278659395,1914101305)[c.start]
    rows = []
    for r in range(c.A+1):
        a = list(range(82))
        for j in range(81,0,-1):
            s = start*pow(16807,81*r+82-j,P)%P
            k = (2*j*s+P)//(2*P)
            a[j],a[k] = a[k],a[j]
        cols = [x if c.crule=='id' else 82*x//c.A for x in range(c.A)]
        row = tuple(a[x] if c.orient=='row' else a.index(x) for x in cols)
        assert [row.index(y) if y in row else -1 for y in range(82)] == c.D[r]
        rows.append(row)
    c.F = tuple(rows)
    c.d = tuple((2*(c.A-1)*(start*pow(16807,81*(c.A+1)+t+1,P)%P)+P)//(2*P)
                for t in range(L.TAPE_LEN))
    assert list(c.d)==c.tape
    return c


def cells(decks):
    from copy import copy
    for cid in range(48):
        c = copy(original(cid))
        c.B = tuple(decks[base.STARTS[c.start][0]])
        yield c


def split(c,wires,target=False):
    """Compute each event's exact row set by inversion and physical forward lists."""
    ys,events = I.traces(c,wires)
    if ys is None:
        assert not target and all(w[c.frame]==c.B[0] for w in wires)
        return None, dict(id=c.cid, status='barred', fail=0)
    ok,ev = eyes.split_check_table(c,ys)
    f = c.frame
    # Group raw wires by every common prefix using sorted neighbors. At a
    # branching prefix collect the entire block, even if it has >2 branches.
    raw = sorted(tuple(w[f:]) for w in wires)
    keys = {()}
    for a,b in zip(raw,raw[1:]):
        if a==b: continue
        t = next((t for t,(x,z) in enumerate(zip(a,b)) if x!=z),None)
        if t is not None:
            keys.add(a[:t])
    direct = {}
    for key in keys:
        t = len(key)
        glyphs = {w[t] for w in raw if len(w)>t and w[:t]==key}
        prev = key[-1] if key else (c.B[0] if f==1 else wires[0][2])
        deck = list(c.B)
        deck.remove(prev)
        rows = [r for r in range(c.A+int(t==0))
                if glyphs.issubset({deck[y] for y in c.F[r]})]
        direct[key] = rows
    assert ok == all(direct.values())
    for e in ev:
        key = tuple(wires[base.PANELS.index(e['panels'][0])][f:f+e['t']])
        assert direct[key]==e['rows']
    assert not ok or len(ev)==len(keys)
    bad = None if ok else ev[-1]['t']
    if target:
        assert spec[c.cid]==dict(cid=c.cid,label=c.label(),split_ok=ok,fail_t=bad,
             fail_panels=None if ok else ev[-1]['panels'],split_events=[e for e in events if e[1]>1])
    return ys,dict(id=c.cid,status='pass' if ok else 'split',fail=bad,events=events)


def ranks(c,js,m,a,u,v,b):
    h = 0
    seq = []
    for t,j in enumerate(js):
        r = (c.tape[t]+u*h+v)%c.A if t else a
        seq.append(c.Q[r][c.C[j]])
        h = (2*h+b[j])%(1<<m)
    return seq


def inverse(c,ys,m,a,u,v,b):
    h = 0
    js = []
    for t,y in enumerate(ys):
        r = (c.tape[t]+u*h+v)%c.A if t else a
        j = c.D[r][y]
        if j<0: break
        js.append(j)
        h = (2*h+b[j])%(1<<m)
    return js


def physical(c,w,m,a,u,v,b):
    """Try forward glyph lists using an explicit suffix rather than an integer update."""
    js = []
    prev = c.B[0] if c.frame==1 else w[2]
    for t,g in enumerate(w[c.frame:]):
        deck = list(c.B)
        deck.remove(prev)
        h = sum(b[j]<<i for i,j in enumerate(reversed(js[-m:])))
        r = a if t==0 else (c.d[t]+v+u*h)%c.A
        row = [deck[y] for y in c.F[r]]
        if g not in row: break
        js.append(row.index(g))
        prev = g
    return js


def replay(c,wires,ys,m,a,u,v,b,expected=None):
    assert len(b)==c.A and set(b)<={0,1} and 0<=a<=c.A
    for i,(w,y) in enumerate(zip(wires,ys)):
        js = physical(c,w,m,a,u,v,b)
        assert len(js)==len(y) and js==inverse(c,y,m,a,u,v,b)
        assert expected is None or js==expected[i]
        assert sd.enc_sd(c.B,ranks(c,js,m,a,u,v,b),c.frame,w[:c.frame])==w


def literal(c,wires,ys):
    """Each result records the first failure per panel (length if complete)."""
    words = []
    for key in L.KEYS:
        alpha = base.keyed(key,c.lang)
        assert alpha==''.join(dict.fromkeys(x for x in key+c.alpha if x in c.alpha))
        for kind,group in [('key',key),('vowel','AEIOU' if c.A==27 else 'AEIOUYÅÄÖ')]:
            b = tuple(int(ch in group) for ch in alpha)
            for m in DEPTHS:
                args = m,c.A,1,0,b
                lens,texts = [],[]
                for i,w in enumerate(wires):
                    js = inverse(c,ys[i],*args) if ys is not None else []
                    assert physical(c,w,*args)==js
                    n = len(js)
                    assert sd.enc_sd(c.B,ranks(c,js,*args),c.frame,w[:c.frame])==w[:c.frame+n]
                    lens.append(n)
                    texts.append(''.join(alpha[j] for j in js))
                words.append((key,kind,m,b,lens,texts))
    return words
