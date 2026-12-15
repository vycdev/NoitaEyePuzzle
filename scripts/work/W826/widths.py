"""Follow-up 1. Independent bits per read and arbitrary register length."""
import json
from itertools import product
from time import process_time
from collections import Counter
import sys
from model import I, OUT, cells, split, save, prepare, rng
from controls import plant, wires_for


def unbounded(c,seq,u,v,m):
    """Integer histories. Without truncation only the residue need be retained."""
    if not any(row[seq[0]]>=0 for row in c.D): return 0
    q = 1<<m if m else c.A
    states = {0,1}
    for t in range(1,len(seq)):
        good = {2*h%q for h in states if c.D[(c.tape[t]+v+u*h)%c.A][seq[t]]>=0}
        if not good: return t
        states = good | {(h+1)%q for h in good}
    return len(seq)


def forward(c,seq,u,v,m):
    """Generate candidate binary strings and inspect the row's forward list."""
    if not any(seq[0] in row for row in c.F): return 0
    old = {''}
    for clock,y in enumerate(seq[1:],1):
        possible = set()
        for prior in old:
            for digit in '01':
                text = (prior+digit)[-m:] if m else prior+digit
                # In the no-truncation case coalesce equal residues too.
                value = int(text,2)
                if y in c.F[(u*value+v+c.d[clock])%c.A]:
                    possible.add(text if m else format(value%c.A,'b'))
        if not possible: return clock
        old = possible
    return len(seq)


def table(c,seq,alg):
    hist,wide = Counter(),Counter()
    ok = 0
    vector = bytearray()
    for u in range(c.A):
        for v in range(c.A):
            K = alg(c,seq,u,v,0)
            vector.append(K)
            wide[K] += 1
            ok += K==len(seq)
            for m in range(1,K):
                stop = alg(c,seq,u,v,m)
                vector.append(stop)
                hist[m,stop] += 1
                ok += stop==len(seq)
    return vector,dict(infinite=dict(wide),short=[[m,t,n] for (m,t),n in sorted(hist.items())],
                max_t=max([*wide]+[t for m,t in hist]),viable=ok)


def controls():
    r = rng('widths')
    from types import SimpleNamespace
    total = 0
    for i in range(160):
        A = r.choice((3,4,5))
        f = [r.sample(range(A+2),A) for _ in range(A+1)]
        d = [r.randrange(A) for _ in range(8)]
        c = SimpleNamespace(A=A,F=f,d=d,tape=d,
            D=[[row.index(y) if y in row else -1 for y in range(A+2)] for row in f])
        y = [r.randrange(A+2) for _ in d]
        u,v = r.randrange(A),r.randrange(A)
        for m in range(9):
            best = 0
            for b in product((0,1), repeat=7):
                if not any(y[0] in row for row in f): continue
                t = 1
                while t<len(y):
                    h = sum(z*(1<<j) for j,z in enumerate(reversed(b[max(0,t-m) if m else 0:t])))
                    if y[t] not in f[(d[t]+v+u*h)%A]: break
                    t += 1
                best = max(t,best)
            assert unbounded(c,y,u,v,m)==forward(c,y,u,v,m)==best
            total += 1
    for cid in range(48):
        c,js,m,a,u,v,b = plant(cid)
        ys,w = wires_for(c,js,m,a,u,v,b)
        assert split(c,w)[1]['status']=='pass'
        for seq in ys:
            assert unbounded(c,seq,u,v,m)==forward(c,seq,u,v,m)==len(seq)
    return dict(tiny=total,full=48*9)


def projected(tag,w,decks):
    saved = json.loads((OUT/(tag+'.json')).read_text())
    for c in cells(decks):
        ys,rec = split(c,w,tag=='eyes')
        assert rec==saved['splits'][c.cid]
        if rec['status']=='pass': yield c,ys


def run(tags):
    checks = controls()
    print(checks,flush=True)
    records = {}
    detail = {}
    cpu = Counter()
    for tag,w,decks in I.packets():
        if tag not in tags: continue
        tic = process_time()
        eligible = list(projected(tag,w,decks))
        prep = process_time()-tic
        out = []
        for c,ys in eligible:
            paired = []
            for alg in (unbounded,forward):
                tic = process_time()
                rows = [table(c,seq,alg) for seq in ys]
                cpu[alg.__name__] += process_time()-tic
                paired.append(rows)
            assert paired[0]==paired[1]
            rows = [q[1] for q in rows]
            if tag=='eyes': detail[c.cid] = rows
            out.append(dict(id=c.cid,max_t=[q['max_t'] for q in rows],
                            viable=[q['viable'] for q in rows],
                            checks=sum(sum(q['infinite'].values())+sum(n for _,_,n in q['short']) for q in rows)))
        records[tag] = dict(cells=out,common=prep)
        print(tag,'checks',sum(q['checks'] for q in out),'viable',sum(sum(q['viable']) for q in out),
              'max',max((max(q['max_t']) for q in out),default=None),dict(cpu),flush=True)
    if detail: save('width_detail',detail)
    save('width_'+tags[0],dict(records=records,cpu=dict(cpu),controls=checks))


if __name__=='__main__':
    prepare(True)
    run([k+str(i) for k in ('R','H') for i in range(8)] if sys.argv[1]=='compare' else ['eyes'])
