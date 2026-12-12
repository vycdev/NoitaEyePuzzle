"""Simultaneous W/D/T classification, equality bounds and paired tails."""
from evaluate import *
from fractions import Fraction

def tail(w,n):
    if n==0:return Fraction(1)
    z=sum(math.comb(n,k) for k in range(w,n+1))
    # Independent adjacent-coefficient recurrence
    c=1
    total=0
    for k in range(n+1):
        if k>=w:total+=c
        c=c*(n-k)//(k+1)
    assert total==z
    return Fraction(z,1<<n)

def direct(lang):
    equal=json.loads((OUT/('directData'+lang+'.json')).read_text())['equal']
    with (TMP/(lang+'DirectLogit.txt')).open() as f:
        res={}
        for mode in ['hidden','marked']:
            v=[list(map(float,next(f).split()[:3])) for _ in range(3072+2048*12)]
            cal=v[:3072];test=v[3072:]
            cuts=[sorted(x[0]-x[j] for x in cal[j::3])[927] for j in (1,2)]
            for m,alias in enumerate(['cycle','iid']):
                name=lang+mode+alias
                rows=[test[6*m+j::12] for j in range(6)]
                calls=[sum(x[0]-x[1]>cuts[0] and x[0]-x[2]>cuts[1] for x in r) for r in rows]
                assert calls==[sum(min(a-b-cuts[0],a-c-cuts[1])>0 for a,b,c in r) for r in rows]
                tests={}
                for j,k in enumerate('TIJ',2):
                    diff=[(a[0]-a[2])-(b[0]-b[2]) for a,b in zip(rows[0],rows[j])]
                    wins=sum(x>0 for x in diff)
                    ties=diff.count(0)
                    assert ties>=equal[m][k]
                    assert abs(calls[0]-calls[j])<=2048-ties
                    tests[k]=dict(wins=wins,ties=ties,identical=equal[m][k],p=tail(wins,2048-ties))
                res[name]=dict(cuts=cuts,calls=calls,paired=tests)
        assert not f.read()
    return res

if __name__=='__main__':
    start=time.perf_counter()
    res={}
    for lang in s.BOOK:res.update(direct(lang))
    ordered=sorted([t for v in res.values() for t in v['paired'].values()],key=lambda t:t['p'])
    assert len(ordered)==24
    high=Fraction()
    for i,t in enumerate(ordered):
        high=max(high,t['p']*(24-i))
        t['holm']=format(float(min(high,1)),'.8g') if high>Fraction(1,10**290) else '<1e-290'
        t['pass']=high<=Fraction(1,20)
        t['p']=str(t['p'])
    for k,v in res.items():
        print(k,v['calls'],[(x['wins'],x['ties'],x['identical'],x['holm']) for x in v['paired'].values()],flush=True)
    res['seconds']=time.perf_counter()-start
    (OUT/'direct.json').write_text(json.dumps(res)+'\n')
