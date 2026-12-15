"""Cross-check only named W795 receipts. No new searches or access to selections."""
from collections import Counter
import json
from pathlib import Path
from math import comb
from fractions import Fraction

R=Path(__file__).resolve().parents[3]/'results/work/W795'
files='controls forks literal decisions proofs width sharing exchange monotone extended completed control_order split recheck digits guided confirmed rotated tie_breaks branches exception two fast tight nulls last_checks'.split()
def read(name):return json.loads((R/(name+'.json')).read_text())
def totals(names):
    costs=[read(f).get('cpu',[0,0]) for f in names]
    return [round(sum(column),3) for column in zip(*costs)]

def audit():
    sizes=[(R/(name+'.json')).stat().st_size for name in files]
    print('bytes',sum(sizes),'max',max(sizes))
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    assert len(read('controls')['cases'])==48
    assert all(v[-1][0]==v[-2][0]=='yes' for v in read('controls')['cases'])
    assert all(sum(h.values())==2000 for *_,h in read('forks')['rows'])
    lit=read('literal')
    assert len(lit['rows'])==17
    for p in lit['rows']:
        assert not p['complete'] and not p['deleted'] and sum(p['hist'].values())==5832
    dec=read('decisions')
    assert len(dec['cyclic'])==43 and len(dec['rows'])==68
    for packet,deck,f,n,rows in dec['rows']:
        assert n=={1:897,3:895}[f]
        assert len(rows)==108 and all(a[0] in ('row','pair','prop') and b[0] in ('row','clock','branch') for a,b in rows)
    assert len(read('proofs')['rows'])==216
    assert len(read('sharing')['rows'])==108
    ex=read('exchange')
    assert len(ex['rows'])==54
    for (name,b),(label,nominal,unique,done,hist,strict) in zip(lit['books'].items(),ex['rows']):
        assert name==label and unique==done and not strict
        assert nominal==comb(82,2)-sum(comb(m,2) for m in Counter(b).values())
        assert len(hist)==34 and all(sum(d.values())==done and all('3' not in k for k in d) for d in hist)
    mi=read('monotone')
    active={(b,j):q for b,j,q,*_ in mi['rows']}
    for f in ('extended','completed'):
        for b,j,q in read(f)['rows']:
            assert 'cap' in [x[0] for x in active[b,j]]
            active[b,j]=q
    assert len(active)==1462 and all(x[0]==y[0]=='no' for x,y in active.values())
    assert sum(value for key,value in read('control_order')['controls'].items() if key.startswith('free') and key.endswith('yes'))==96
    sub=read('split')
    assert len(sub['rows'])==5848 and all(x==[120,775] for x in sub['parts'])
    by={(j,arm,label,s):[x,y] for j,arm,label,s,x,y in sub['rows']}
    assert len(by)==5848
    for j,arm,label,s,x,y in read('recheck')['rows']:
        assert any(z[0]=='cap' for z in by[j,arm,label,s])
        by[j,arm,label,s]=[x,y]
    for j0,j1 in ((0,2),(2,18),(18,34)):
        print('split',j0,Counter((arm,x[0],y[0]) for (j,arm,b,s),(x,y) in by.items() if j0<=j<j1))
    assert all('cap' not in (x[0],y[0]) for x,y in by.values())
    assert all((x[0]=='yes')==(y[0]=='yes') for x,y in by.values())
    digits=read('digits')
    active={(n,d,b):(x[0],y[0]) for n,d,b,x,y in digits['rows']}
    assert len(active)==1462
    guided=read('guided')
    assert all(q[-1][0]=='yes' for q in guided['plants']) and len(guided['plants'])==48
    for n,d,b,runs in guided['rows']:
        if runs[-1][0]=='yes':active[n,d,b]=('yes','yes')
    for n,d,b,result in read('confirmed')['rows']:
        if result[0]=='yes':active[n,d,b]=('yes','yes')
    for name in ('rotated','tie_breaks'):
        for n,d,b,v in read(name)['rows']:
            if v and (v[-1][-1][0] if name=='rotated' else v[-1][0])=='yes':active[n,d,b]=('yes','yes')
    for n,d,b,g,u,h,v,q in read('branches')['rows']:
        if q.get('yes'):active[n,d,b]=('yes','yes')
    print('unordered',Counter((n[0],z) for (n,d,b),z in active.items()))
    assert all(x==y for x,y in active.values())
    assert all((b.startswith('FI') and 'cycle' not in b)==(x=='yes') for (n,d,b),(x,y) in active.items())
    first=read('exception')
    fast=read('fast')
    assert all(x[0]==y[0]==3 for x,y in first['plants'])
    for i,j,q in fast['single']['rows']:
        first['rows'][i][2][j]=q
    assert len(first['rows'])==34 and all(len(r)==460 and all(max(x[0],y[0])<3 for x,y in r) for n,d,r in first['rows'])
    both=read('two')
    assert len(both['rows'])==34 and all(len(r)==1094 for n,d,r in both['rows'])
    assert all(x[0]==y[0]==3 for x,y in read('tight')['plants'])
    def apply(changes):
        for i,j,x,y in changes:
            prev=both['rows'][i][2][j]
            assert any(row[0]==4 for row in prev)
            for u,v in zip(prev,(x,y)):assert u==v or u[0]==4
            both['rows'][i][2][j]=[x,y]
    apply(fast['rows'])
    for name in ('tight','nulls'):
        for run in read(name)['passes']:apply(run['rows'])
    apply(read('last_checks')['rows'])
    def status(x,y):
        assert not (min(x,y)<3 and max(x,y)==3)
        return 'yes' if 3 in (x,y) else 'cap' if 4 in (x,y) else 'no'
    results=Counter()
    for n,d,data in both['rows']:
        for (b,e,s),(x,y) in zip(both['settings'],data):
            verdict=status(x[0],y[0])
            if n=='eye':assert verdict=='no'
            results[n[0],b[:2],verdict]+=1
    print('two exceptions',results)
    # Any one size can be kept on R or F when the other five are free.
    for label,b in lit['books'].items():
        if not label.startswith('FI') or '/cycle/' in label:continue
        sizes=set(Counter(b).values())-{1}
        assert sizes=={2,3,4,5,6,10}
        for m in sizes:
            for o in range(m):
                f=Fraction(2*o+1,2*m)
                r=Fraction(o,m-1) if o<m-1 else (1+Fraction(2*m-3,2*m-2))/2
                assert 0<=f<1 and 0<=r<1 and int(m*f)==int((m-1)*r+Fraction(1,2))==o
    print('solver CPU',totals(files))
    assert max(totals(files))<1500

if __name__=='__main__':audit()
