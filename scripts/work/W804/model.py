"""W804. Literal decodes, physical replay and the two exact row-set constructions."""
import json
import random
import sys
import types
from collections import defaultdict, Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GEN = ROOT/'generated/work_W804'
OUT = ROOT/'results/work/W804'
# Redirect W790's two output directories and its W756 adapter before import.
path = HERE.parent/'W790/inputs.py'
I = types.ModuleType('input804')
I.__file__ = str(path)
code = path.read_text().replace('work_W790', 'work_W804').replace('results/work/W790','results/work/W804')
exec(compile(code, str(path), 'exec'), I.__dict__)
L, B, SD, IDS = I.L, I.base, I.sd, I.IDS
assert I.GEN == GEN == L.GEN and I.OUT == OUT
K = I.load(709, 'w709lib')
assert K.KEYWORDS == L.KEYS
sys.path.append(str(HERE.parent/'W746'))
if hasattr(int,'bit_count'):
    import difference as D
else:
    # Python 3.9 compatibility for W746.
    import re
    D=types.ModuleType('difference')
    path=HERE.parent/'W746/difference.py'
    exec(compile(re.sub(r'(\w+)\.bit_count\(\)',r'bin(\1).count("1")',path.read_text()),str(path),'exec'),D.__dict__)
save = I.save
lengths = [98, 102, 117, 101, 136, 123, 118, 119, 113]
assert __debug__


def rng(*tag):
    return random.Random('/'.join(map(str, (804,) + tag)))


def prepare(real=False):
    I.prepare(real)
    en = ROOT/'data/reference_texts/kalevala_english_pg5186.txt'
    (L.IN/en.name).write_bytes(en.read_bytes())
    if real:
        w = L.eye_wires()
        assert w == K.load_wires() and [len(v)-1 for v in w] == lengths
        for p, n in ((0, 24), (6, 20)):
            assert len({tuple(v[1:n+1]) for v in w[p:p+3]}) == 1
            assert len({v[n+1] for v in w[p:p+3]}) == 3
        return w


def packets(wires):
    for i in range(8):
        p = list(range(83))
        rng('body',i).shuffle(p)
        yield 'R'+str(i), [[w[0]]+[p[a] for a in w[1:]] for w in wires], B.decks()
    for i in range(8):
        p = list(range(74))
        rng('head',i).shuffle(p)
        decks = {k:tuple(v[t] for t in p)+v[74:] for k,v in B.decks().items()}
        yield 'H'+str(i), wires, decks
    yield 'eyes', wires, B.decks()


def splits(wires):
    old = json.loads((ROOT/'results/work/W756/split.json').read_text())
    out = []
    for cid in range(48):
        c = L.Cell(cid)
        yss = [L.trace(c,w) for w in wires]
        ok,ev = I.eyes.split_check_table(c,yss)
        ok2,bad = I.eyes.split_check_physical(c,wires)
        assert ok == ok2
        e = ev[-1]
        z = dict(cid=cid,label=c.label(),split_ok=ok,fail_t=None if ok else e['t'],
                 fail_panels=None if ok else e['panels'],
                 split_events=[[s['t'],s['nvals'],len(s['rows'])] for s in ev if s['nvals']>=2])
        assert z == old[cid]
        if not ok:
            a = e['t']+c.frame
            ps = [B.PANELS.index(p) for p in bad[1]]
            assert e['t']==bad[0] and e['panels']==bad[1]
            gs = {wires[p][a-1] if e['t'] else c.first_prev() for p in ps}
            assert len(gs) == 1 and not e['rows']
            out.append([cid,a,gs.pop(),len(ps),e['nvals']])
    assert len(out) == 36
    return out


def key(c,word):
    a = B.keyed(word,c.lang)
    assert a == ''.join(dict.fromkeys(ch for ch in word+c.alpha if ch in c.alpha))
    return a, [ord(word[c.B.index(g)%len(word)])%c.A for g in range(83)]


def emit(c,head,js,r,H,k):
    w = list(head)
    for t,j in enumerate(js):
        g = c.B[0] if not t and c.frame==1 else w[-1]
        row = r if not t else (H[g]+k[t])%c.A
        deck = list(c.B)
        deck.remove(g)
        w.append(deck[c.Q[row][c.C[j]]])
    return w


def read(c,w,ys,r,H,k):
    # Compare inverse lookup against forward emission of every column,
    # including the first point of failure.
    js = []
    for t,y in enumerate(ys):
        i = c.frame+t
        g = c.B[0] if t==0 and i==1 else w[i-1]
        row = r if not t else (H[g]+k[t])%c.A
        j = c.D[row][y]
        deck = [v for v in c.B if v!=g]
        hits = [l for l,col in enumerate(c.C) if deck[c.Q[row][col]]==w[i]]
        assert hits == ([] if j<0 else [j])
        if j<0:
            break
        js.append(j)
    assert emit(c,w[:c.frame],js,r,H,k)==w[:c.frame+len(js)]
    return js


def literal(c,wires,ys):
    results = []
    for word in L.KEYS:
        alpha,H = key(c,word)
        check = [None]*83
        for i,g in enumerate(c.B):
            check[g] = ord((word*83)[i])%30
        assert check==H
        texts,complete = [],[]
        for n,(w,y) in enumerate(zip(wires,ys)):
            js = read(c,w,y,30,H,c.tape)
            texts.append(''.join(alpha[j] for j in js))
            if len(js)==len(y):
                complete.append(B.PANELS[n])
        results.append([word,texts,complete])
    return results


def groups(c,wires,ys):
    # Inverse image of every observed SD rank. At reset no H or k involved.
    m = c.A
    masks = [D.bits(r for r in range(m) if c.D[r][y]>=0) for y in range(82)]
    reset = set(range(m+1))
    events = defaultdict(list)
    for p,(w,seq) in enumerate(zip(wires,ys)):
        reset &= {r for r in range(m+1) if c.D[r][seq[0]]>=0}
        for t,y in enumerate(seq[1:],1):
            events[w[c.frame+t-1],83+t].append((p,y))
    edges = {}
    for e,ev in sorted(events.items(),key=lambda z:z[0][::-1]):
        mask = (1<<m)-1
        for p,y in ev:
            mask &= masks[y]
        edges[e] = mask
    return reset,edges,events


def forward(c,wires):
    # Physical forward list at each event. No use of inverse tables or y.
    tables = [{row[x] for x in c.C} for row in c.Q]
    ok = [set() for _ in range(82)]
    for r,tab in enumerate(tables):
        for i in tab:
            ok[i].add(r)
    first,rev = set(range(c.A+1)),{}
    for t in reversed(range(max(map(len,wires))-c.frame)):
        i = c.frame+t
        for w in reversed(wires):
            if len(w)<=i:
                continue
            g = c.B[0] if i==1 else w[i-1]
            deck = list(c.B)
            deck.remove(g)
            choices = ok[deck.index(w[i])]
            if t:
                rev.setdefault((g,t+83),set(range(c.A))).intersection_update(choices)
            else:
                first &= choices
    return first,rev


def fixed(m,edges,rev,k):
    # Exact for the supplied tape, no symmetry reduction.
    allowed = [set(range(m)) for _ in range(83)]
    first = None
    for (g,v),mask in edges.items():
        allowed[g] &= {(x-k[v-83])%m for x in D.members(mask)}
        if not allowed[g] and first is None:
            first = (g,v-83)
    incidences = [[] for _ in range(83)]
    for (g,v),s in rev.items():
        incidences[g].append((k[v-83],s))
    for g,checks in enumerate(incidences):
        assert allowed[g]=={h for h in range(m) if all((h+d)%m in s for d,s in checks)}
    if first is not None:
        return first,sum(not row for row in allowed),None
    return None,0,[min(row) for row in allowed]


def replay(c,wires,ys,r,H,k,expected=None):
    assert 0<=r<=c.A and all(0<=x<c.A for x in H) and all(0<=x<c.A for x in k)
    for i,(w,y) in enumerate(zip(wires,ys)):
        js = read(c,w,y,r,H,k)
        assert len(js)==len(y) and (expected is None or js==expected[i])


def check(c,wires,ys):
    reset,edges,ev = groups(c,wires,ys)
    f,rev = forward(c,wires)
    assert f == reset and edges=={e:D.bits(s) for e,s in rev.items()}
    bad,count,H = fixed(c.A,edges,rev,c.tape)
    if reset and H is not None:
        replay(c,wires,ys,min(reset),H,c.tape)
    failed = [[v-83+c.frame,g,[p for p,y in ev[g,v]]] for (g,v),d in edges.items() if not d]
    stats = dict(reset=len(reset),edges=len(edges),multi=sum(len(set(y for p,y in s))>1 for s in ev.values()),
                 empty=failed,S_bad=count,S_first=None if bad is None else [bad[1]+c.frame,bad[0]],
                 S='reset' if not reset else 'H' if bad is not None else 'yes')
    return stats,reset,edges,rev


def replay_free(c,wires,ys,r,sol):
    H = [sol.get(g,0) for g in range(83)]
    k = [(-sol.get(83+t,0))%c.A for t in range(max(map(len,ys)))]
    replay(c,wires,ys,r,H,k)
