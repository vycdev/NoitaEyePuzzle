"""Cross-check compact receipts using independent score paths."""
from collections import Counter
import json, time
import screen as sc
import replay, stress, conditional, reuse


def read(name):
    return json.loads((sc.OUT/(name+'.json')).read_text())


def verify_stress(X,G):
    data = read('stress')
    C = list(conditional.classes(X,G))
    checked = 0
    for i,f in enumerate(sc.F):
        for mode,cases in [('reserved',24),('ceiling',96)]:
            arm = mode+'-'+f
            g = G[i]
            rows = iter(data[arm]['rows'])
            for k in range(cases):
                r = sc.rng(arm,k)
                pair = list(stress.reserved(X,g,r)) if mode=='reserved' else conditional.relabel(X,C,3*i,r)
                for tag,Z in zip(('tail','random'),pair):
                    row = next(rows)
                    if mode=='ceiling':
                        r = sc.rng('ceiling-shift-'+f+'-'+tag,k)
                    S = sc.shifts(Z,r)
                    p = []
                    for j,groups in enumerate(G):
                        T,counts = replay.reverse(Z,groups)
                        # Recompute contrasts from summed role differences.
                        def measure(s):
                            h,t,m,b,u,v = [sum(z) for z in zip(*(a[b] for a,b in zip(T,s)))]
                            return t/counts[1]-h/counts[0],(u-v)/9,t/counts[1]-m/counts[2],(b-v)/9
                        stat = measure(S[0])
                        if j==i:
                            assert all(abs(a-row['stat'][b])<1e-12 for a,b in zip(stat,(0,1,2,4)))
                        null = list(map(measure,S))
                        p.extend(sum(v[c]>=stat[c]-1e-12 for v in null)/len(S) for c in (0,1))
                    q = [max(min(1,u*sum(b>=u for b in p)) for u in p if u<=a) for a in p]
                    assert row['adj']==q[2*i:2*i+2]
                    assert row['call']==(max(row['adj'])<=.05 and
                                         min(row['stat'][c] for c in (0,1,2,4))>0)
                    total = Counter(sum(Z,[]))
                    end = Counter(x[j] for x,line in zip(Z,g) for j in {b-1 for a,b in line})
                    assert row['exclusive']==sum(v for u,v in end.items() if v==total[u])
                    checked+=1
            assert next(rows,None) is None
    return checked


def verify_reuse(X,G):
    # Twice the count = sum of squared global counts less within-panel squares.
    d = read('reuse')
    M = reuse.masks(G)
    count = 0
    for i,f in enumerate(sc.F):
        for size in (3,9):
            arm = f'reuse-{f}-{size}'
            for k,pair in enumerate(d[arm]['pairs']):
                r = sc.rng(arm,k)
                for Y,row in zip(reuse.plant(X,M[3*i],size,r),pair):
                    S = sc.shifts(Y,r)
                    for idx,m in enumerate(M):
                        panels = []
                        for x,g in zip(Y,m):
                            arr = []
                            for s in range(len(x)-24):
                                a = Counter(x[24+(j-24+s)%(len(x)-24)] for j in g)
                                arr.append((a,sum(v*v for v in a.values())))
                            panels.append(arr)
                        def pairs(s):
                            h = {}
                            sub = 0
                            for a,b in zip(panels,s):
                                freq,loss = a[b]
                                sub+=loss
                                for label,v in freq.items():
                                    h[label] = h.get(label,0)+v
                            return (sum(v*v for v in h.values())-sub)//2
                        vals = list(map(pairs,S))
                        assert vals[0]==row['obs'][idx]
                        assert sum(a>=vals[0] for a in vals)/len(S)==row['p'][idx]
                    assert sc.holm(row['p'])==row['holm']
                    count+=1
    return count


def main():
    start = time.perf_counter()
    X,G,_ = replay.inputs()
    full = read('bias')['full']
    assert len(full)==96
    for row,(f,k,tag,Z,sites,S) in zip(full,sc.packets(X,G,'full',24,1)):
        assert (f,k,tag)==(row['f'],row['k'],row['tag'])
        replay.check(Z,G,S,row['result'])
    print('full 96',time.perf_counter()-start,flush=True)
    assert verify_stress(X,G)==480
    print('stress 480',time.perf_counter()-start,flush=True)
    assert verify_reuse(X,G)==192
    print('reuse 192',time.perf_counter()-start,flush=True)
    if (sc.OUT/'sync.json').exists():
        sync = read('sync')['eye']
        assert all(sync[k]==v for k,v in read('orientation')['all'].items())
        print('synchronized ranks OK')

if __name__=='__main__':
    main()
