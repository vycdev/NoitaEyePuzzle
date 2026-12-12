"""One type at a time, using the observed anonymous sign multiplicities."""
from collections import Counter
import itertools
import json
import time
import dual
from dual import Tableau, dot
from test_screen import L, OUT, eye
from rare import certify


def panel(w):
    f = Counter(w)
    inv = Counter(f.values())
    q = max(inv)
    edges = {tuple(sorted((f[a],f[b]))) for a,b in zip(w,w[1:])}
    r = certify(w)
    obs = tuple(inv[k] for k in range(1,q+1))+(-len(w),-r['weight'],-r['internal']//2)
    groups = {}
    for cap in range(1,6):
        group = []
        for d in range(1+max(cap,2)):
            for profile in itertools.combinations_with_replacement(sorted(inv),d):
                counts = Counter(profile)
                if counts-inv or (d>cap and profile not in edges):
                    continue
                s = max(0,4-sum(profile)) if d>cap else 0
                t = int(s==2)
                group.append((sum(profile),tuple(counts[i] for i in range(1,q+1))+(-sum(profile),-s,-t)))
        groups[cap] = group
    return obs,groups


def oracle(panels,groups,prices):
    # Optimize each attainable frequency separately before combining panels.
    lookup = []
    pos = 0
    for target,menu in panels:
        x = prices[pos:pos+len(target)]
        pos += len(x)
        row = {}
        for cap,choices in menu.items():
            best = {}
            for f,r in choices:
                v = dot(x,r)
                if f not in best or v>best[f][0]:
                    best[f] = (v,r)
            row[cap] = best
        lookup.append(row)
    bad = []
    for caps,counts in groups.items():
        scores = [0.]
        history = []
        for menu,b in zip(lookup,caps):
            vals = menu[b]
            nxt = [-1e20]*min(len(scores)+max(vals),counts[-1]+1)
            back = [None]*len(nxt)
            for k,(v,r) in vals.items():
                for h,y in enumerate(scores):
                    if h+k>=len(nxt):
                        break
                    if v+y>nxt[h+k]:
                        nxt[h+k] = v+y
                        back[h+k] = (k,r)
            scores = nxt
            history.append(back)
        if len(scores)<=counts[0]:
            continue
        score,t = max((scores[i],i) for i in counts if i<len(scores))
        if score<=1+1e-7:
            continue
        rows = []
        for table in reversed(history):
            k,row = table[t]
            rows.append(row)
            t -= k
        r = sum(reversed(rows),())
        assert not t and abs(dot(prices,r)-score)<1e-5
        bad.append((score,r))
    return sorted(bad,reverse=True)


def main():
    before = time.perf_counter()
    panels = list(map(panel,eye()))
    target = sum((p[0] for p in panels),())
    dual.M = len(target)
    tab = Tableau(target)
    groups = {}
    for p in range(1,1028):
        caps = tuple(min(5,(p*n+3080)//3081) for n in L)
        groups.setdefault(caps,[]).append(p)
    best = 0.
    trace = []
    for i in range(2000):
        x = tab.optimize()
        cuts = oracle(panels,groups,x)
        ratio = dot(x,target)/(cuts[0][0] if cuts else 1.)
        if ratio>best:
            coeff = [int(round(v*1000000)) for v in x]
            best = ratio
        trace.append([len(cuts),ratio])
        if i%20==0 or not cuts:
            print(i,tab.pivots,len(cuts),best,flush=True)
        if not cuts:
            break
        for _,r in cuts[:6]:
            tab.append(r)
    result = dict(coeff=coeff,target=target,trace=trace,pivots=tab.pivots,seconds=time.perf_counter()-before)
    (OUT/'partitions.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
