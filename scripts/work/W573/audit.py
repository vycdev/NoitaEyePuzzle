"""CSV-only verification of the lower cores and saved full-size capacity witnesses."""
import json
from itertools import product
from pathlib import Path
from collections import Counter
from core import packet, TABLES, intervals

ROOT=Path('results/work/W573')
rows=packet()
counts=Counter()
files=set()


def receipt(name):
    p=ROOT/(name+'.json')
    files.add(p)
    assert p.stat().st_size<2**20
    return json.loads(p.read_text())


def mask(depths):
    return sum(1<<d for d in set(depths))


def read(p,tab,s,bank,positions=None,fold=True,missed=(),changes=(),n=83):
    # Signed last clocks, front negative, back positive.
    last={}
    m=len(tab)//2
    expected={t:j for q,t,j in missed if p==q}
    faults={t:(a,b) for q,t,a,b in changes if p==q}
    if positions is not None:
        assert len(positions)==len(rows[p])
    for t,g in enumerate(rows[p]):
        seen=g in last
        if seen:
            key=last[g]
            pos=sum(x<key for x in last.values())
            if key>0:
                pos+=n-len(last)
            lo=hi=pos
        else:
            lo=sum(x<0 for x in last.values())
            hi=n-1-(len(last)-lo)
        feasible=[i for i in range(lo,hi+1)
                  if bank>>(min(i,n-1-i) if fold else i)&1]
        assert bool(feasible)==(t not in expected)
        if positions is not None:
            j=positions[t]
            assert lo<=j<=hi and (j in feasible if feasible else expected[t]==j)
        action=tab[2*s+seen]
        if t in faults:
            old,q=faults[t]
            assert action==old and old!=q and 0<=q<2*m
            action=q
        last[g]=(t+1)*(1 if action>=m else -1)
        s=action%m
    counts['panel walks']+=1


def complete(v):
    bank=v['bank'] if isinstance(v['bank'],int) else mask(v['bank'])
    for p,s in enumerate(v['starts']):
        read(p,v['table'],s,bank,v['positions'][p],
             missed=v.get('missed',()),changes=v.get('changes',()))


def main():
    screen=receipt('screen')
    for axis in ['folded','absolute']:
        v=screen[axis]['witness']
        assert len(v['lower'])==len(v['bank'])==screen[axis]['minimum']
        for p,(s,line) in enumerate(zip(v['starts'],v['reads'])):
            reads=[int(x[1:]) if x[0]=='F' else 82-int(x[1:]) for x in line.split()]
            read(p,v['table'],s,mask(v['bank']),reads,axis=='folded')
        right=-1
        for l,h,p,t,a in v['lower']:
            assert right<l<=h
            right=h
            assert rows[p][a]==rows[p][t] and a>=0 and rows[p][t] not in rows[p][a+1:t]
            token=v['reads'][p].split()[t]
            assert l==h==int(token[1:])
    for k,item in receipt('core')['cores'].items():
        costs=[]
        panels=item['panels']
        for table in TABLES:
            parts=[]
            for p in panels:
                choices=[]
                for s in (0,1):
                    values=intervals(rows[p],table,s)
                    ds=set()
                    for q,t in item['events']:
                        if q==p:
                            h,l=values[t]
                            assert l==h and rows[p][t] in rows[p][:t]
                            ds.add(h)
                    choices.append(ds)
                parts.append(choices)
            for sets in product(*parts):
                costs.append(len(set.union(*sets)))
        assert min(costs)==int(k)
        counts['core settings']+=len(costs)
    private=receipt('private')['records']
    assert len(private)==511
    for i,(c,b,j,start,r,rm,d,dm,opts) in private.items():
        assert [c,r,d]==[bin(x).count('1') for x in (b,rm,dm)]
        for p,(q,s) in zip([p for p in range(9) if int(i)>>p&1],opts):
            read(p,TABLES[j],start>>p&1,b)
            read(p,TABLES[q],s,dm)
    for r in '01':
        for name in ['states','direction']:
            for v in receipt(name+r).values():
                if 'positions' in v:
                    complete(v)
        for v in receipt('independent'+r).values():
            if 'positions' in v:
                for p,table in enumerate(v['tables']):
                    read(p,table,0,v['bank'],v['positions'][p])
    for v in receipt('groups')['results']:
        for p,subset in enumerate(v['choice']):
            tab,starts=v['rules'][str(subset)]
            read(p,tab,starts[p],v['bank'],v['positions'][p])
    for results in [receipt('exceptions')['answers'],receipt('local')]:
        for v in results.values():
            if 'positions' in v:
                complete(v)
    for run in receipt('update'):
        complete(run['30'])
        assert run['27']['best']==10
    for r in '01':
        v=receipt('double'+r)
        if 'positions' in v:
            complete(v)
    orbit_costs=[]
    for r in '01':
        v=receipt('total'+r)['eyes']
        complete(v)
        assert v['upper']==len(v['changes']) and max(Counter(z[0] for z in v['changes']).values())<=2
        costs={}
        upper=19
        for j,lower,before,after in v['records']:
            assert upper==before and after<=before
            if after<before:
                assert lower<=after
            upper=after
            tab=TABLES[j]
            for flip,swap in product(range(2),repeat=2):
                other=tuple((tab[i^(swap*2)]^(flip*2)^swap) for i in range(4))
                assert costs.setdefault(other,lower)==lower
        assert len(costs)==256 and v['lower']==min(costs.values()) and v['upper']==upper
        orbit_costs.append((costs,upper))
    assert orbit_costs[0]==orbit_costs[1]
    for r in '01':
        gap=receipt('gap'+r)['eyes']['records']
        assert len(gap)==4 and sorted(x[1] for x in gap)==[10,11,11,11]
        assert {x[0] for x in gap}=={v[0] for v in receipt('total'+r)['eyes']['records'] if v[1]==9}
        rows_checked=receipt('complete'+r)['eyes']['rows']
        assert [x[1] for x in rows_checked if x[0]=='M']==[4622123007]
        assert [x[1] for x in rows_checked if x[0]=='G' and x[3]]==[5]
        assert rows_checked[-1][0:2]==['C',0]
    for report in receipt('size'):
        for n,(r,c,j,settings) in report['results'].items():
            if int(n)>0:
                assert r==c==33
    for name in ['direction','parity']:
        a,b=[receipt(name+r) for r in '01']
        for m in '45':
            assert a[m]['H']==b[m]['H'] and a[m]['P']==b[m]['P']==[0,0,0]
    for v in receipt('privateclock'):
        assert all(not row[0] for checks in v['results'].values() for row in checks[1:])
    size=sum(p.stat().st_size for p in files)
    assert size<5*2**20
    print(counts,len(files),size,max(p.stat().st_size for p in files))


if __name__=='__main__':
    main()
