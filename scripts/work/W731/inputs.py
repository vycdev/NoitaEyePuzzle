"""Generate W731 numerical decisions. Trials with known keys live only in this file."""
from pathlib import Path
from itertools import product, combinations
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter

ROOT = Path(__file__).resolve().parents[3]
for old in (709, 720, 721):
    sys.path.insert(0, str(ROOT / 'scripts/work' / f'W{old}'))
import w720lib as base
import w709lib
import w721lib

base.IN = ROOT / 'results/work/W671'
BULK = ROOT / 'generated/work_W731'
OUT = ROOT / 'results/work/W731'
EN, FI = base.LANGS
RUNS = ((0, 1, 29, 33), (0, 1, 37, 50), (6, 8, 25, 28), (6, 8, 29, 32), (6, 8, 38, 41))
KEYS = w709lib.KEYWORDS
assert KEYS == base.KEYWORDS
FRAME = [1, 3]
# Factor order is also the numerical cell id (0-based).
CELLS = list(product(range(3), ('row', 'inv'), (EN, FI), ('id', 'spread'), FRAME, ('row', 'out')))
P = 2147483647


def check_stream(n, count, s):
    """Separate arithmetic: random removal from a shrinking pool, swap-pop."""
    a = list(range(n))
    back = []
    draws, picks = [], []
    for _ in range(count):
        s = 16807 * s % P
        q, r = divmod((len(a)-1)*s, P)
        j = q + int(2*r > P)
        draws.append(s)
        picks.append(j)
        back.append(a[j])
        a[j] = a[-1]
        a.pop()
    return a + back[::-1], draws, picks, s


def material():
    ref = json.loads((base.IN / 'deck.json').read_text())
    assert (ref['p'], ref['multiplier'], ref['initial_state']) == (P, 16807, 234899046)
    decks = base.decks()
    d, draws, js, s = check_stream(83, 82, 234899046)
    d9, _, _, s9 = check_stream(83, 9, 234899046)
    assert (d9, d) == (list(decks['D9']), list(decks['D']))
    assert [d, draws, js, s] == [ref[k] for k in ('deck','raw_draws','j','state_after_shuffle')]
    assert d[74:] == d9[74:] == ref['c0_by_id'] == base.C0
    assert (s9, s, s*16807 % P) == tuple(s for _,s in base.STARTS)
    return decks


def setup(cell, word=KEYS[0], L=160):
    start, orient, lang, cols, f, mode = cell
    st = base.Setting(start, orient, lang, word, cols, f)
    n = st.A if mode == 'row' else 82
    # Compare W720’s shuffle with independent removal and the modular jump.
    s = base.STARTS[start][1]
    direct = []
    for _ in range(st.A+1):
        a, _, _, s = check_stream(82, 81, s)
        if orient == 'inv':
            a = [a.index(i) for i in range(82)]
        direct.append(a)
    assert tuple(map(tuple, direct)) == st.Q
    post = base.STARTS[start][1] * pow(16807, 81*(st.A+1), P) % P
    assert s == post
    tape = []
    for t in range(L):
        s, k = base.draw(s, n)
        z = post * pow(16807, t+1, P) % P
        assert s == z and k == (2*(n-1)*z+P)//(2*P)
        tape.append(k)
    st.mode, st.tape, st.post = mode, tape, post
    # Explicit encoder for a second route through the literal trials.
    st.table = [[r[x if cols == 'id' else 82*x//st.A] for x in range(st.A)] for r in direct]
    return st


def alphabet(st, word):
    letters = base.ALPHA[st.lang]
    key = ''.join(dict.fromkeys(ch for ch in unicodedata.normalize('NFC', word).upper()+letters if ch in letters))
    assert base.keyed(word, st.lang) == key and len(key) == st.A
    return key


def emit(st, p, k, x):
    if st.mode == 'out':
        return (st.table[p][x]+k) % 82
    return st.table[st.A if p == st.A else (p+k) % st.A][x]


def encode(st, head, xx, digits):
    prev = st.A
    seq = list(head)
    assert len(head) == st.frame and len(digits) >= len(xx)
    for x, k in zip(xx, digits):
        y = emit(st, prev, k, x)
        last = st.B[0] if len(seq)==1 else seq[-1]
        seq.append([g for g in st.B if g != last][y])
        prev = x
    return seq


def trace(st, wire):
    ys = base.index_seq(st.B, wire[st.frame:], st.initial_prev())
    assert w721lib.y_sd(st.B, wire, st.frame) == (ys, None)
    assert w721lib.enc_sd(st.B, ys, st.frame, wire[:st.frame]) == wire
    return ys


def literal(st, wire, ys, digits):
    """Inverse and explicit physical-glyph trials, including first illegality."""
    xx, p = [], st.A
    assert len(ys) == len(wire)-st.frame <= len(digits)
    for t, (y, k) in enumerate(zip(ys, digits)):
        r = (p+k) % st.A if t and st.mode=='row' else p
        i = (y-k) % 82 if st.mode=='out' else y
        x = st.Cinv.get(st.Qinv[r][i])
        c = t+st.frame
        prev = st.B[0] if c == 1 else wire[c-1]
        deck = [v for v in st.B if v != prev]
        hits = [a for a in range(st.A) if deck[emit(st, p, k, a)] == wire[c]]
        assert hits == ([] if x is None else [x])
        if x is None:
            break
        xx.append(x)
        p = x
    n = st.frame+len(xx)
    assert encode(st, wire[:st.frame], xx, digits) == wire[:n]
    return xx


def write_case(f, idx, st, ys, eqs=()):
    print(idx, st.A, 82, int(st.mode=='out'), len(ys), len(eqs), file=f)
    for r in st.table:
        print(*r, file=f)
    for y in ys:
        print(len(y), *y, file=f)
    for u,v,lo,hi in eqs:
        print(u,v,lo,hi, file=f)


def eyes():
    wires = w721lib.load_messages(str(ROOT/'data/derived/messages.json'))
    assert wires == w721lib.load_trigrams(str(ROOT/'data/derived/trigrams.csv'))
    assert [w[0] for w in wires] == base.C0
    assert all(w[1:3]==[66,5] and all(x!=y for x,y in zip(w,w[1:])) for w in wires)
    for rows, size in [(wires[:3],24), (wires[6:],20)]:
        assert all(next(i for i,(a,b) in enumerate(zip(u[1:],v[1:])) if a!=b)==size
                   for u,v in combinations(rows,2))
    for u,v,l,h in RUNS:
        assert wires[u][l:h]==wires[v][l:h] and all(wires[u][c]!=wires[v][c] for c in (l-1,h))
    return wires


def book(lang):
    name = 'kalevala_english_pg5186.txt' if lang==EN else 'kalevala_finnish_pg7000.txt'
    raw = (ROOT / 'data/reference_texts' / name).read_text()
    expected = re.sub('[^A-ZÅÄÖ]+' if lang==FI else '[^A-Z]+',' ',unicodedata.normalize('NFC', raw).upper()).strip()
    assert base.normalize_text(raw, base.ALPHA[lang]) == expected
    return expected


def disjoint(st, rng):
    """Make two-event packets that admit every panel alone and no common tape."""
    n = st.A if st.mode=='row' else 82
    pairs = list(product(range(n),repeat=2))
    available = {}
    for trial in range(1000):
        left = set(pairs)
        ys = []
        for b in range(9):
            u,v = rng.choice(pairs)
            x,z = rng.randrange(st.A),rng.randrange(st.A)
            i = emit(st, st.A, u, x)
            j = emit(st, x, v, z)
            ys.append([i,j])
            if (i,j) not in available:
                ok = set()
                for k in range(n):
                    r = st.Cinv.get(st.Qinv[st.A][(i-k)%82 if st.mode=='out' else i])
                    if r is not None:
                        for m in range(n):
                            a = r if st.mode=='out' else (r+m)%st.A
                            if st.Qinv[a][(j-m)%82 if st.mode=='out' else j] in st.Cinv:
                                ok.add((k,m))
                available[i,j] = ok
            assert (u,v) in available[i,j]
            left &= available[i,j]
        if not left:
            return ys
    raise AssertionError('conflict plant construction')


def controls():
    rng = random.Random(731)
    books = {lang:book(lang) for lang in (EN, FI)}
    # Full size, unequal endings. Four changes in two pairs, same-clock rejoin.
    lengths = [96,101,107,112,136,119,124,111,121]
    stats = Counter()
    with (BULK/'plant.in').open('w') as f, (BULK/'conflict.in').open('w') as g:
        for i,cell in enumerate(CELLS):
            st = setup(cell)
            b = books[st.lang]
            for widx,word in enumerate(KEYS):
                alpha = alphabet(st, word)
                xx = []
                for length in lengths:
                    offset = rng.randrange(len(b)-length+1)
                    xx.append(list(map(alpha.index, b[offset:offset+length])))
                for u,v in [(0,1),(6,8)]:
                    xx[v][20:45] = xx[u][20:45]
                    for t in range(27,31):
                        xx[v][t] = (xx[v][t]+rng.randrange(1,st.A)) % st.A
                for kind in (['literal','free'] if widx==0 else ['literal']):
                    n = st.A if st.mode=='row' else 82
                    tape = st.tape if kind=='literal' else [rng.randrange(n) for _ in range(max(lengths))]
                    if kind=='free':
                        while any(tape[:-d]==tape[d:] for d in range(1,len(tape))):
                            tape = [rng.randrange(n) for _ in range(max(lengths))]
                    ys = []
                    for j,seq in enumerate(xx):
                        h = [base.C0[j],66,5][:st.frame]
                        wire = encode(st,h,seq,tape)
                        y = trace(st,wire)
                        assert literal(st,wire,y,tape) == seq
                        ys.append(y)
                        stats[kind+'_panels'] += 1
                        stats[kind+'_events'] += len(seq)
                    if kind=='free':
                        eq = [(0,1,31,45),(6,8,31,45)]
                        write_case(f,i,st,ys,eq)
                        # Make the optional rejoin premise false on true digits.
                        stats['planted_unequal_at_27'] += int(xx[0][27]!=xx[1][27])
            write_case(g,i,st,disjoint(st,rng))
    return stats


def packet():
    wires = eyes()
    out, hist, complete = [], Counter(), []
    with (BULK/'eye.in').open('w') as f:
        for i,cell in enumerate(CELLS):
            st = setup(cell)
            ys = [trace(st,w) for w in wires]
            write_case(f,i,st,ys,[(u,v,l-st.frame,h-st.frame) for u,v,l,h in RUNS])
            first = None
            for key in KEYS:
                alpha = alphabet(st,key)
                depths = []
                for j,(w,y) in enumerate(zip(wires,ys)):
                    xx = literal(st,w,y,st.tape)
                    txt = ''.join(alpha[x] for x in xx)
                    assert [alpha.index(ch) for ch in txt]==xx
                    if len(xx)==len(y):
                        complete.append([i,key,base.PANELS[j],txt])
                    depths.append(len(xx))
                    hist[len(xx)]+=1
                if first is None:
                    first = depths
                assert depths == first
            out.append(dict(id=i,cell=cell,post=st.post,first_draw=st.tape[0],prefix=first))
    data = dict(lengths=list(map(len,wires)),keys=KEYS,histogram=hist,complete=complete,cells=out)
    (OUT/'literal.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    print(data['lengths'], hist, 'complete',complete)


if __name__=='__main__':
    start = time.monotonic()
    material()
    if sys.argv[1]=='controls':
        stats = controls()
        print(stats)
        (OUT/'controls.json').write_text(json.dumps(stats,indent=1)+'\n')
    elif sys.argv[1]=='eyes':
        packet()
    print('seconds',round(time.monotonic()-start,3))
