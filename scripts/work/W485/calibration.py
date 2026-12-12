"""Finite ceiling for all within-bin orderings of observed path counts."""
from common import *
from fractions import Fraction
from itertools import permutations
from grade_rep import interval
from replicate import interior

def optimum(hist,k):
    total=sum(hist.values())
    false=sum(n for (v,b),n in hist.items() if b)
    levels=sorted({v for v,b in hist})
    counts={v:(hist[v,False],hist[v,True]) for v in levels}
    def rate(v):
        a,b=counts[v]
        return Fraction(a,a+b)
    def score(order):
        # Twice the concordant pairs. Fill each score level proportionally.
        f=false
        u=0
        remaining=k
        error=0
        for v in order:
            a,b=counts[v]
            f-=b
            u+=a*(2*f+b)
            if remaining>=a+b: error+=b
            elif remaining>0: error+=Fraction(remaining*b,a+b)
            remaining-=a+b
        assert f==0 and remaining<=0
        return u,error
    order=sorted(levels,key=rate,reverse=True)
    u,er=score(order)
    n=0
    for p in permutations(levels):
        v,r=score(p)
        assert v<=u and r>=er
        n+=1
    # Alternative pairwise formula and per-cell selection with fractional costs.
    assert u==sum(max(a*y,b*x) for a,b in counts.values() for x,y in counts.values())
    weights=sorted(Fraction(b,a+b) for a,b in counts.values() for _ in range(a+b))
    assert er==sum(weights[:k])
    return u,er,false*(total-false),n,len(levels)

def main():
    start=time.monotonic()
    books=[book(l) for l in ('EN','FI')]
    out={}
    for name in ['rank','rep']:
        path=WORK/(name+'.json')
        seal=read(OUT/('seal.json' if name=='rank' else 'rep_seal.json'))
        assert sha256(path.read_bytes()).hexdigest()==seal['rank']['sha256']
        stats=defaultdict(list)
        for rec in read(path):
            if rec['arm']=='twin': continue
            idx=(rec['master']-BASE)%2
            text=s.graph_copy(s.tree_source(books[idx],s.derive(rec['master'],'source'),'P')[0],s.FULL)
            deep=interior(rec['raw'])
            for mode in ('single','joint'):
                hist=defaultdict(Counter)
                quotas=Counter()
                errs=0
                for st,i,x,j,y,base,d,p,*rest in rec['rows']:
                    v=base if mode=='single' else (base,deep[i,x,j,y])
                    bad=text[i][x]!=text[j][y]
                    hist[st][v,bad]+=1
                    quotas[st]+=d
                    errs+=bad*d
                results=[optimum(g,quotas[st]) for st,g in hist.items()]
                u,er,n,orders=[sum(a[t] for a in results) for t in range(4)]
                auc=u/(2*n) if n else None
                gain=Fraction(errs-er,sum(quotas.values()))
                stats[mode+'/'+('EN','FI')[idx]].append((auc,er,gain,orders,max(a[4] for a in results)))
        for key,rows in stats.items():
            label=name+'/'+key
            g=[float(r[2]) for r in rows]
            out[label]=dict(auc=mean(a[0] for a in rows if a[0]!=None),
                            errors=float(sum(a[1] for a in rows)),gain=mean(g),
                            limits=interval(g,rng('calibration',label)),wins=sum(v>0 for v in g),
                            losses=sum(v<0 for v in g),orders=sum(a[3] for a in rows),
                            maxlevels=max(a[4] for a in rows))
    save(OUT/'calibration.json',dict(summary=out,seconds=time.monotonic()-start))
    print(out)
if __name__=='__main__': main()
