"""Pack contradictions and isolate conditional-only rejections."""
from inputs import (BULK, OUT, CELLS, eyes, setup, trace, RUNS, emit)
from itertools import product
from collections import Counter
import json
import random
import time

def packing(intervals):
    # Half-open; an optimal dual hitting set takes the last point per interval.
    out, hits = [], []
    for l,r in sorted(intervals, key=lambda lr:lr[::-1]):
        if not hits or l>hits[-1]:
            out.append((l,r))
            hits.append(r-1)
    assert all(any(l<=t<r for t in hits) for l,r in intervals)
    assert all(b<=c for (a,b),(c,d) in zip(out,out[1:]))
    # Independent DP scanning possible start points in reverse.
    n = max((r for l,r in intervals),default=0)
    dp = [0]*(n+1)
    for t in range(n-1,-1,-1):
        dp[t] = max([dp[t+1]] + [1+dp[r] for l,r in intervals if t==l])
    assert dp[0] == len(out)
    return out


def check_packing():
    rng = random.Random(731)
    for _ in range(500):
        spans = []
        for j in range(rng.randrange(12)):
            i = rng.randrange(8)
            spans.append((i,rng.randrange(i+1,9)))
        gold = min(bits.bit_count() for bits in range(256)
                   if all(bits & ((1<<r)-(1<<l)) for l,r in spans))
        assert gold == len(packing(spans))


def investigate(cell, t):
    st = setup(cell)
    lines = [trace(st,w)[t:t+8] for w in eyes()]
    groups = [(u,v,max(0,l-st.frame-t), min(8,h-st.frame-t))
              for u,v,l,h in RUNS if max(t+st.frame,l)<min(t+st.frame+8,h)]
    assert len(groups)==2 and st.mode=='out'
    assert all(len(line)==8 for line in lines)
    # Independent forward rank enumeration, including every possible predecessor.
    yset = set(sum(lines,[]))
    M = {y:[{} for _ in range(82)] for y in yset}
    support = {y:[0]*st.A for y in yset}
    for p,k,x in product(range(st.A),range(82),range(st.A)):
        y = emit(st,p,k,x)
        if y in M:
            M[y][k][p]=x
            support[y][p] |= 1<<k
    stats = Counter()
    freq = Counter()
    indiv = [Counter() for _ in groups]
    single = [Counter() for _ in groups]

    def test(tape):
        # Construct all legal trajectories independently from each starting rank.
        paths = []
        for line in lines:
            here = []
            for p in range(st.A):
                v = []
                for y,k in zip(line,tape):
                    p = M[y][k].get(p)
                    if p is None:
                        break
                    v.append(p)
                if len(v)==8:
                    here.append(v)
            assert here
            paths.append(here)
        ok = []
        for g,(u,v,l,h) in enumerate(groups):
            # For each source pair, calculate all positions with equal letters.
            cases = [sum(1<<(j-l) for j in range(l,h) if a[j]==b[j])
                     for a in paths[u] for b in paths[v]]
            # Independent correlation-preserving pair DP, using inverse rows.
            rel = {(i,j,0) for i in range(st.A) for j in range(st.A)}
            for d,k in enumerate(tape):
                after = set()
                for p,q,flag in rel:
                    x = st.Cinv.get(st.Qinv[p][(lines[u][d]-k)%82])
                    z = st.Cinv.get(st.Qinv[q][(lines[v][d]-k)%82])
                    if x is None or z is None:
                        continue
                    if l<=d<h and x==z:
                        flag |= 1<<(d-l)
                    after.add((x,z,flag))
                rel = after
            assert set(cases) == {s for p,q,s in rel}
            for req in range(1<<(h-l)):
                if any(req & s == req for s in cases):
                    indiv[g][req]+=1
            for j in range(l,h):
                if any(s&(1<<(j-l)) for s in cases):
                    single[g][t+st.frame+j]+=1
            ok.append(int((1<<(h-l))-1 in cases))
        freq[''.join(map(str,ok))]+=1

    def go(tape, domains):
        d = len(tape)
        if d==8:
            test(tape)
            return
        legal = (1<<82)-1
        for line,S in zip(lines,domains):
            valid = 0
            row = support[line[d]]
            for p in S:
                valid |= row[p]
            legal &= valid
            if not legal:
                return
        while legal:
            k = (legal&-legal).bit_length()-1
            legal &= legal-1
            stats[d+1]+=1
            assert sum(stats.values())<=5_000_000
            child = []
            for line,S in zip(lines,domains):
                m = M[line[d]][k]
                child.append({m[p] for p in S if p in m})
            go(tape+[k],child)
    go([], [set(range(st.A)) for _ in lines])
    assert stats[8] and not freq['11']
    out = []
    for g,(u,v,l,h) in enumerate(groups):
        # Inclusion-minimal sets of equality positions killing every viable path.
        minimal = []
        for req in range(1,1<<(h-l)):
            if not indiv[g][req] and all(indiv[g][req^b] for b in (1<<i for i in range(h-l)) if req&b):
                minimal.append([t+st.frame+l+i for i in range(h-l) if req>>i&1])
        out.append(dict(pair=[u,v],single={i:single[g][i] for i in range(t+st.frame+l,t+st.frame+h)},
                        minimal=minimal))
    return dict(layers=stats,classes=freq,pairs=out)


def analyze():
    check_packing()
    reset = {}
    for line in (BULK/'reset.txt').read_text().splitlines():
        i,v,d,e,p,o,h,b,*widths = line.split()
        assert v==o=='-' and d==h and e==b
        assert int(d)+1==len(widths) and int(widths[-1])==0
        reset[int(i)] = dict(first=int(d),edges=int(e),widths=list(map(int,widths)))
    data = [[] for _ in CELLS]
    checks = {}
    for line in (BULK/'blocks.txt').read_text().splitlines():
        i,t,v,d,e,b,f,o,q,g,h = line.split()
        assert v==b and o==q and '?' not in line
        i,t,d = map(int,(i,t,d))
        assert (v=='+')==(d==8)
        assert t==24+len(data[i])
        if o!=v:
            checks[i]=investigate(CELLS[i],t)
            assert sum(checks[i]['layers'].values()) == int(g)
        data[i].append((t,d,int(e),int(f),o,int(g),int(h)))
    lengths = json.loads((OUT/'literal.json').read_text())['lengths']
    results = []
    for i,cell in enumerate(CELLS):
        f = cell[4]
        blocks = data[i]
        assert len(blocks)==max(lengths)-f-8-24+1
        intervals = [(f+t,f+t+d+1) for t,d,*_ in blocks if d<8]
        assert intervals[0][0]==24+f
        p = {}
        for raw,late in product((False,True),repeat=2):
            key = ('raw' if raw else 'rank') + ('_late' if late else '')
            spans = [(l-int(raw),r) for l,r in intervals if not late or l-int(raw)>=50]
            p[key] = packing(spans)
        results.append(dict(id=i,reset=reset[i],block_depths=''.join(str(d) for t,d,*_ in blocks),
                            conditional_only=[t for t,d,e,b,o,*_ in blocks if d==8 and o=='-'],
                            edges=[sum(r[j] for r in blocks) for j in (2,3,5,6)],
                            packing=p))
    for mode in ('row','out','all'):
        part = [r for r in results if mode=='all' or CELLS[r['id']][-1]==mode]
        print(mode,len(part),'reset',Counter(r['reset']['first'] for r in part))
        for key in p:
            counts = [len(r['packing'][key]) for r in part]
            print(key,min(counts),max(counts))
        print('fwd, reverse, opt, opt-reverse edges',list(map(sum,zip(*(r['edges'] for r in part)))))
        common = set.intersection(*[{t+CELLS[r['id']][4] for t,d in enumerate(r['block_depths'],24) if d!='8'}
                                    for r in part])
        print('common rejects',min(common), max(common),'holes',sorted(set(range(min(common),max(common)+1))-common))
        print('reset edges',sum(r['reset']['edges'] for r in part))
    for i,obj in checks.items():
        print('copy',i,obj)
    (OUT/'decisions.json').write_text(json.dumps(dict(cells=results,copy=checks),separators=(',',':'))+'\n')


if __name__=='__main__':
    s=time.monotonic()
    analyze()
    print('seconds',round(time.monotonic()-s,3))
