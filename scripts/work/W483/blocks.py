"""Independent row reader and all ordered pairs of intact blocks."""
from collections import Counter, defaultdict
from itertools import combinations
import json
import time
from screen import A, B, MODES, OUT, inputs, pattern, tags, reference, placements


def physical():
    data = json.load(open('data/derived/messages.json'))['messages']
    bodies, breaks = {}, {}
    for n,m in data.items():
        lines = m['rendered_stream'][:-1].split('5')
        seq, stops = [], []
        for u,l in zip(lines[::2],lines[1::2]):
            if seq:
                stops.append(len(seq)-1)
            assert (len(u)+len(l))%3 == 0
            for k in range((len(u)+len(l))//3):
                i = k//2*3
                word = l[i+1:i+3][::-1]+u[i+2] if k%2 else u[i:i+2]+l[i]
                seq.append(int(word,5))
        bodies[n], breaks[n] = seq[1:], stops
    return bodies, breaks


def paircheck(v,ref):
    extra, missing = [], []
    for i,j in combinations(range(len(v)),2):
        if v[i] == v[j] and (i,j) not in ref:
            extra.append([i,j])
        if v[i] != v[j] and (i,j) in ref:
            missing.append([i,j])
    return missing,extra


def relax(v):
    seen = defaultdict(set)
    owner = {}
    ok = True
    count = 0
    for i,(x,y) in enumerate(zip(A+B,v)):
        if i >= 13 and y in seen[x]:
            count += 1
        if i < 13:
            seen[x].add(y)
        ok &= owner.setdefault(y,x) == x
    capacity = max(Counter(owner.values()).values()) if ok else None
    return count,ok,capacity


def independent(v):
    eq = [(i,j) for j in range(31) for i in range(j) if v[i] == v[j]]
    count = len({j for i,j in eq if i < 13 <= j and (A+B)[i]==(A+B)[j]})
    ok = all((A+B)[i]==(A+B)[j] for i,j in eq)
    cap = max(len({v[i] for i,x in enumerate(A+B) if x==c}) for c in set(A+B)) if ok else None
    return count,ok,cap,set(eq)


def check():
    for m in MODES:
        v = pattern(tags(A,m))
        assert relax(v) == independent(v)[:3] == ({'plain':10,'continuous':5,'restart':8}[m],True,1 if m=='plain' else 2)
        assert not relax([0]*31)[1]
        w = list(v)
        w[13:] = [x+40 for x in w[13:]]
        assert relax(w)[0] == 0
    # Change an S to a third sign, retaining the two cross-bound S ties.
    w = list(pattern(tags(A,'continuous')))
    w[16] = 50
    assert relax(w) == independent(w)[:3] == (5,True,3)


def main():
    start = time.monotonic()
    check()
    bodies,breaks = physical()
    assert (bodies,breaks) == inputs()
    frozen = json.loads((OUT/'screen.json').read_text())
    assert frozen['breaks'] == breaks
    assert frozen['sites'] == [list(s) for s in placements(bodies,breaks)]
    refs = {m:reference(A,m) for m in MODES}
    primary = json.loads((OUT/'conflicts.json').read_text())
    for row in primary:
        n,i = row['site']
        a,b = paircheck(bodies[n][i:i+31],refs[row['mode']])
        assert (a,b) == (row['missing'],row['extra']) and row['accepted'] == (not a and not b)
    full = {m:pattern(tags(A,m)) for m in MODES}
    local = {}
    for label,l,r in [('cue',0,13),('warning',13,31)]:
        summary = dict(total=0)
        for m in MODES:
            ref = {(i-l,j-l) for i,j in refs[m] if l<=i<j<r}
            exact,weak = [],[]
            for n,v in bodies.items():
                for i in range(1,len(v)-(r-l)+1):
                    if m == 'plain':
                        summary['total'] += 1
                    w = v[i:i+r-l]
                    miss,extra = paircheck(w,ref)
                    assert (not miss and not extra) == (pattern(w)==pattern(full[m][l:r]))
                    if not miss:
                        weak.append([n,i])
                        if not extra:
                            exact.append([n,i])
            summary[m] = dict(exact=exact,weak=weak,required=sorted(ref))
        local[label] = summary
    hist,valid,cap2 = Counter(),Counter(),Counter()
    counts = Counter()
    best = []
    peak = -1
    for n,v in bodies.items():
        for i in range(1,len(v)-30):
            for j in range(i+13,len(v)-17):
                w = v[i:i+13]+v[j:j+18]
                c,ok,cap = relax(w)
                d,good,k,eq = independent(w)
                assert (c,ok,cap) == (d,good,k)
                hist[c] += 1
                if ok:
                    valid[c] += 1
                    if cap <= 2:
                        cap2[c] += 1
                if c > peak:
                    best,peak = [],c
                if c == peak:
                    best.append((n,i,j,ok,cap))
                p = pattern(w)
                for mode in MODES:
                    assert (p==full[mode]) == (refs[mode]==eq)
                    counts[mode+'_exact'] += int(p==full[mode])
                    counts[mode+'_weak'] += int(refs[mode] <= eq)
    assert sum(hist.values()) == sum((len(v)-30)*(len(v)-31)//2 for v in bodies.values())
    result = dict(local=local,all=sum(hist.values()),counts=counts,hist=hist,valid=valid,cap2=cap2,
                  peak=peak,best=best,seconds=time.monotonic()-start)
    (OUT/'blocks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__ == '__main__':
    main()
