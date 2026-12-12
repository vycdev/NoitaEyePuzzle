"""Descriptive decomposition with no further selection or statistical calls."""
from folds import *

def kind(p,i):
    if i==24: return 'first'
    if i in G[p][-1]: return 'terminal'
    return 'interior'

def analysis(rows,rule):
    totals=Counter(); panel=Counter(); sign=Counter()
    drop=Counter(); support=Counter()
    for p in P:
        for i in F[p]:
            assert i in K[p]
        assert 24 in F[p] and 24 in G[p][0] and len(G[p][0])==1
        for arm in ('later','interior'):
            support[arm]+=any(kind(p,i)==arm or (arm=='later' and kind(p,i)!='first') for i in F[p])
    for row in rows:
        te=row[0]; c=row[rule]
        if len(c)<6: continue
        for p in te:
            bg=set(K[p])-F[p]
            for a in c:
                avg=Fraction(sum(X[p][i]==a for i in bg),len(bg))
                for i in F[p]:
                    d=(int(X[p][i]==a)-avg)/len(F[p])/504
                    totals[kind(p,i)]+=d
                    sign[a]+=d
                    panel[names[p]]+=d
            for arm in ('later','interior'):
                sites=[i for i in F[p] if (kind(p,i)!='first' if arm=='later' else kind(p,i)=='interior')]
                if sites:
                    diff=Fraction(sum(X[p][i] in c for i in sites),len(sites))-Fraction(sum(X[p][i] in c for i in bg),len(bg))
                    drop[arm]+=diff/(support[arm]*56)
    weights_by_cell=weights(X,[row[:4] for row in rows])
    def count(p,i):
        a,b=weights_by_cell[p][i]
        return a if rule==1 else a-b
    alt=Counter(); alt_sign=Counter(); alt_panel=Counter(); alt_drop=Counter()
    for p in P:
        bg=set(K[p])-F[p]
        base=Fraction(sum(count(p,i) for i in bg),len(bg))
        for i in F[p]:
            alt[kind(p,i)]+=(count(p,i)-base)/(504*len(F[p]))
            for name in ('later','interior'):
                ok=lambda j: kind(p,j)!='first' if name=='later' else kind(p,j)=='interior'
                if ok(i):
                    alt_drop[name]+=(count(p,i)-base)/(sum(map(ok,F[p]))*56*support[name])
        for i in K[p]:
            value=Fraction(count(p,i),504*(len(F[p]) if i in F[p] else -len(bg)))
            alt_sign[X[p][i]]+=value
            alt_panel[names[p]]+=value
    for a,b in ((totals,alt),(sign,alt_sign),(panel,alt_panel),(drop,alt_drop)):
        assert all(a[k]==b[k] for k in set(a)|set(b))
    def convert(v): return {k:float(n) for k,n in v.items()}
    avg=sum(totals.values())
    return dict(mean=float(avg),by_type=convert(totals),by_panel=convert(panel),by_rank=convert(sign),
                leave_rank={k:float(avg-v) for k,v in sign.items()},support=support,restricted=convert(drop))

def main():
    start=time.monotonic()
    report=json.loads((OUT/'folds_eye.json').read_text())
    rows=report['folds']
    out={}
    for rule in (1,2):
        result=analysis(rows,rule)
        assert abs(result['mean']-(report['mean'][0]-(rule-1)*report['mean'][1]))<1e-14
        out[rule]=result
        print(result['by_type'],result['restricted'],result['support'])
        print(sorted(result['by_rank'].items(),key=lambda z:-abs(z[1]))[:5])
    out['fixed_hits']=[(names[p],i,kind(p,i),X[p][i]) for p in test for i in sorted(F[p]) if X[p][i] in select(X)]
    out['seconds']=time.monotonic()-start
    (OUT/'influence.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__': main()
