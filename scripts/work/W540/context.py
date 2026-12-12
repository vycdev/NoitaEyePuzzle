"""Both occurrences with the common identifying line retained."""
import json
import time
from itertools import combinations
from collections import Counter, defaultdict
from .screen import OUT, K
from .replay import source, tokens, physical, windows, pattern, relation, direct


def errors(s,w):
    groups = defaultdict(list)
    for c,u in zip(s,w):
        groups[u].append(c)
    cost = sum(len(g)-max(Counter(g).values()) for g in groups.values())
    # Remove subsets until the remaining occurrences are all compatible.
    alt = 0
    for g in groups.values():
        if len(g)>1:
            alt += next(len(g)-n for n in range(len(g),0,-1)
                        if any(len(set(t))==1 for t in combinations(g,n)))
    assert cost==alt
    return cost


def scan(text,side,bodies,starts=None):
    s = tokens(text,side)[0]
    x = pattern(s)
    assert direct(s,x)==relation(s,x)==(True,True,True)
    j = next(i for i,v in enumerate(x) if i!=v)
    x[j] = 82
    assert direct(s,x)==relation(s,x)==(False,False,True)
    x = pattern(s)
    x[0] = next(v for v in x if v!=0 and v!=x[1])
    assert not direct(s,x)[2] and errors(s,x)==1
    counts, matches = Counter(),[[],[],[]]
    for (n,a,d),w in windows(bodies,len(s)):
        if starts and (d<0 or a not in starts[n]):
            continue
        r = relation(s,w)
        assert direct(s,w)==r
        c = errors(s,w)
        assert (c==0)==r[2]
        counts[c]+=1
        for k,ok in enumerate(r):
            if ok:
                matches[k].append((n,a,s,w))
    res = dict(length=len(s),windows=sum(counts.values()),survivors=list(map(len,matches)),
               minimum=min(counts),at_min=counts[min(counts)])
    return res,matches


def main():
    bodies,cuts = physical()
    starts = {n:cs+[1] for n,cs in cuts.items()}
    raw = K.read_text().splitlines()
    common = 'MÄRKÄHATTU KARJANPAIMEN'
    for i in [5791,6437]:
        assert raw[i-1].strip(' ",').upper()==common
    couplets = [common+' '+l for l in source()]
    out = {}
    local = [[],[]]
    for side in 'LR':
        out['short'+side] = scan(' '.join(source()),side,bodies,starts)[0]
        for j,text in enumerate(couplets):
            out[str(j)+side],matches = scan(text,side,bodies)
            local[j].append(matches)
        for d in [1,-1]:
            out['joined'+str(d)+side] = scan(' '.join(couplets[::d]),side,bodies)[0]
    joint = [0]*3
    for k in range(3):
        for l in local[0]:
            for r in local[1]:
                for n,a,s,x in l[k]:
                    for o,b,t,y in r[k]:
                        if o==n and b<a+len(s) and a<b+len(t):
                            continue
                        assert relation(s+t,x+y)==direct(s+t,x+y)
                        joint[k]+=relation(s+t,x+y)[k]
    out['joint'] = joint
    print(out)
    (OUT/'context.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    start = time.perf_counter()
    main()
    print(time.perf_counter()-start)
