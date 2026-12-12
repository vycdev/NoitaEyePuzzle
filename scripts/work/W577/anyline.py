"""Common non-space pattern with arbitrary four-part word lengths."""
from time import perf_counter
from collections import Counter,defaultdict
from itertools import combinations
import json
from scan import OUT,rng,shuffled,code
from replay import raw,pairset


def matches(y):
    left = defaultdict(list)
    right = defaultdict(list)
    for j,x in enumerate(y):
        for i in range(1,len(x)-3):
            loc = defaultdict(list)
            for k in range(i,min(i+25,len(x))):
                loc[x[k]].append(k-i)
                n = k+1-i
                if n<4:
                    continue
                z = x[i:k+1]
                views = []
                if n<=22:
                    views.append((n,None,code(z)))
                if n>=7:
                    for c,v in loc.items():
                        if (len(v)==3 and v[0] and v[2]<n-1 and v[1]-v[0]>1 and v[2]-v[1]>1):
                            views.append((n-3,tuple(v),code(z.replace(bytes([c]),b''))))
                for units,space,p in views:
                    left[j,k+1,units,p].append((space,i))
                    right[j,i,units,p].append((space,k+1))
    found = {}
    for (j,k,n,p),options in left.items():
        neighbors = [(j+1,1)] if k==len(y[j]) else [(j,k),(j,k+1)]
        for h,l in neighbors:
            for t,end in right.get((h,l,n,p),()):
                for s,i in options:
                    if s and t and s!=t:
                        continue
                    key = j,i,k,h,l,end,n
                    score = n-len(set(p))
                    if key in found:
                        assert found[key]==score
                    found[key] = score
    return found


def replay(y):
    found = {}
    for n in range(4,23):
        breaks = [(a,b+1,c+2) for a,b,c in combinations(range(1,n),3)]
        for j,x in enumerate(y):
            for a,b in [(0,0),(0,1),(1,0),(1,1)]:
                w,v = n+3*a,n+3*b
                for i in range(1,len(x)-w+1):
                    k = i+w
                    neighbors = [(j,k),(j,k+1)] if k<len(x) else [(j+1,1)]
                    for h,l in neighbors:
                        if h==len(y) or l+v>len(y[h]):
                            continue
                        z,r = x[i:k],y[h][l:l+v]
                        check = z if a else r
                        if (a or b) and len(set(check))>len(check)-2:
                            continue
                        for mask in breaks if a or b else [()]:
                            if a and not (z[mask[0]]==z[mask[1]]==z[mask[2]] and z.count(z[mask[0]])==3):
                                continue
                            if b and not (r[mask[0]]==r[mask[1]]==r[mask[2]] and r.count(r[mask[0]])==3):
                                continue
                            left = [u for q,u in enumerate(z) if not a or q not in mask]
                            right = [u for q,u in enumerate(r) if not b or q not in mask]
                            if pairset(left)==pairset(right):
                                found[j,i,k,h,l,l+v,n] = n-len(set(right))
                                break
    return found


def plants():
    for r in range(24):
        n = r%12+8
        gen = rng('words',r)
        cuts = sorted(gen.sample(range(1,n),3))
        v = list(range(n))
        v[-2:] = [0,1]
        def make(s,off):
            return bytes(z for i,u in enumerate(v) for z in
                         ([off+25,u+off] if s and i in cuts else [u+off]))
        a,b = make(r%2,0),make(r//2%2,30)
        k = len(a)+1
        g = r//4%3
        if g<2:
            packet = [bytes([82])+a+bytes([79])*g+b]
            key = 0,1,k,0,k+g,len(packet[0]),n
        else:
            packet = [bytes([82])+a,bytes([82])+b]
            key = 0,1,k,1,1,len(packet[1]),n
        assert matches(packet)[key]==2 and matches(packet)==replay(packet)
        packet[-1] = packet[-1][:-1]+bytes([77])
        assert key not in matches(packet) and matches(packet)==replay(packet)


def stats(hit,cap):
    rows = [(k,v) for k,v in hit.items() if k[-1]-v<=cap]
    best = max(v for _,v in rows)
    top = sorted(k for k,v in rows if v==best)
    return dict(n=len(rows),best=best,ties=len(top),first=top[:10],
                longest=max(k[-1] for k,v in rows),
                lengths=sorted([*k,c] for k,c in Counter((key[-1],v) for key,v in rows).items()))


def main():
    start = perf_counter()
    plants()
    y = raw()
    hits = matches(y)
    assert hits==replay(y)
    result = {cap:stats(hits,cap) for cap in (22,11)}
    print(result,flush=True)
    dist = Counter()
    for r in range(999):
        d = matches(shuffled(y,rng('N1',r)))
        dist[max(d.values()),max(v for k,v in d.items() if k[-1]-v<=11)] += 1
    result['null'] = sorted([*k,v] for k,v in dist.items())
    result['seconds'] = perf_counter()-start
    print(result['null'],result['seconds'])
    (OUT/'anyline.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    main()
