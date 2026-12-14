"""Generate entire gap-count histograms in base larger than the legal panel count."""
from trial663 import Counter, Fraction, math, time, save, OUT, json, old
from inc_exact663 import allocations
from itertools import permutations
import hub663 as hub


def brute():
    n=0
    for s in ('00112233','00011122','000011112','000111222','00001122'):
        for L,R in ((None,None),('0','1'),('1','1'),('2',None)):
            h=[Counter() for _ in range(3)]
            c=Counter(s)
            for w in set(permutations(s)):
                if w[0]==L or w[-1]==R or any(a==b for a,b in zip(w,w[1:])): continue
                edges=Counter(zip(w,w[1:]))
                h[0][len(w)-1-len(edges)]+=1
                h[1][sum(v>1 for v in edges.values())]+=1
                if max(edges.values())<=2:h[2][len(w)-1-len(edges)]+=1
            base=24*(math.factorial(len(s))+1)
            for hist,series in zip(h,[(base//2,base**2//6,base**3//24),(base//2,base//6,base//24),(base//2,0,0)]):
                val=hub.clean(tuple(sorted(c.values(),reverse=True)),c[L],c[R],L==R and L is not None,series)
                assert val==sum(base**j*v for j,v in hist.items()), (s,L,R,series,val,hist)
                n+=1
    return n


def table(counts,runs,check,series,base):
    total=0
    for cells,factor in allocations(counts,runs):
        total+=factor*math.prod(hub.clean(*cell,series=series) for cell in cells)
    ans=[]
    while total:
        total,v=divmod(total,base)
        ans.append(v)
    assert ans[0]==check['empty'] and (sum(ans)==check['den'] or series[1]==0)
    return ans


def main():
    start=time.monotonic()
    t0=time.process_time()
    checks=brute()
    print(checks,flush=True)
    ref=json.loads((OUT/'exact_incidence.json').read_text())
    bound=json.loads((OUT/'proof.json').read_text())
    x,h,r=old.load()
    hist=Counter({0:1})
    matched=Fraction(1)
    panels=[]
    for p,m in enumerate(x):
        c=Counter(v for i,v in enumerate(m) if i not in h[p])
        runs=[(b-a,m[a-1],m[b] if b<len(m) else None) for j,a,b in r if j==p]
        row=ref['panels'][p]
        base=24<<row['den'].bit_length()
        f=table(c,runs,row,(base//2,base**2//6,base**3//24),base)
        o=dict(panel=row['panel'],gaps=f)
        fresh=Counter()
        for j,n in hist.items():
            for a,b in enumerate(f): fresh[j+a]+=n*b
        hist=fresh
        if len(runs)==1:
            g=table(c,runs,row,(base//2,base//6,base//24),base)
            d=table(c,runs,row,(base//2,0,0),base)
            assert all(t<=g[j] and t<=f[j] for j,t in enumerate(d))
            moments=[sum(math.comb(j,k)*v for j,v in enumerate(g)) for k in (1,2,3)]
            assert moments==bound['panels'][p]['moments']
            o.update(types=g,doubles=d)
        if row['panel']=='W2':
            matched*=Fraction(o['doubles'][2],row['den'])
        else:
            matched*=Fraction(f[0],row['den'])
        panels.append(o)
        print(o['panel'],len(f),time.process_time()-t0,flush=True)
        for func in (hub.prefix,hub.high_part,hub.component):func.cache_clear()
    n=sum(hist.values())
    assert 1-Fraction(hist[0],n)==Fraction(ref['fraction'])
    info=dict(audit=checks,rates=[hist[j]/n for j in range(max(hist)+1)],
              matched=str(matched),p_matched=float(matched),cpu=time.process_time()-t0,
              seconds=time.monotonic()-start)
    save('gap_counts',dict(**info,panels=panels))
    print(info['rates'][:6],info['p_matched'])


if __name__=='__main__':main()
