"""Recount all decisions from compact receipts and verify the 7-site certificate."""
from screen import *
from support import feasible

def read(stem):
    return json.loads((OUT/(stem+'.json')).read_text())

def decision(hits,m,k):
    lo,hi=sorted(hits)
    return 20*k*(1+lo)<=m+1 and 20*(k-1)*(1+hi)<=m+1

def verify(stem,r,m,k):
    if stem=='screen':
        assert r['hits']==[m,m] and r['totals']==[0,0,0]
        assert r['hist']==[[0,0,0,m]]
        assert not r['call']
        return
    h=list(map(max,zip(*(law['hits'] for law in r['laws'].values()))))
    assert all(0<=a<=m for a in h)
    if stem=='partial':
        a,b,n,f,d=r['obs']
        assert r['call']==(b>0 and decision(h[:2],m,k))
        assert r['rotate']==(n>0 and f>0 and d>0 and decision(h[2:],m,8))
        assert r['max_nodes']<=5000000
        return
    if stem=='overlap':
        f,d,_=r['obs']
        n=32
    else:
        n,f,d=r['totals']
        rows=r['actual'][1] if stem=='single' else r['observed'][0]
        assert [n,f,f-d]==list(map(sum,zip(*rows)))
    assert all(-n<=v<=n and (n-v)%2==0 for v in (f,f-d))
    assert r['call']==(n>0 and f>0 and d>0 and decision(h,m,k))

def certificate():
    x,m=load()
    sets=read('screen')['names']
    rows=[sorted(s,key=w.index) for w,s in zip(x,sets)]
    # Three disjoint local lower bounds, then the separate three-cycle.
    used=set()
    for i,j,minimum in [(0,5,1),(3,5,2),(4,5,3)]:
        names=set(sets[i])&set(sets[j])
        sites={(k,v) for k in (i,j) for v in names}
        assert not sites&used
        used|=sites
        for d in range(minimum+1):
            if any(feasible([[v for v in rows[k] if v in names and (k,v) not in removed]
                             for k in (i,j)]) for removed in combinations(sorted(sites),d)):
                assert d==minimum
                break
        else: raise AssertionError
    for i,a,b in [(0,63,31),(4,31,8),(3,8,63)]:
        assert rows[i].index(a)<rows[i].index(b)
        assert not {(i,a),(i,b)}&used
    drop={(NAMES.index(s),k) for s,k in read('defects')['exemption']}
    assert len(drop)==7
    assert feasible([[v for v in r if (i,v) not in drop] for i,r in enumerate(rows)])

def run():
    certificate()
    for stem,k in [('screen',2),('single',4),('overlap',6),('rotate',8),('counts',8),('partial',10)]:
        if stem=='partial':
            a,b=read('partial0'),read('partial1')
            data=dict(eye=a['eye'])
            for arm in ['common','independent','last']:
                data[arm]=[(a if i%2==0 else b)[arm][str(i)] for i in range(24)]
        else:
            data=read(stem)
        if 'eye' in data:
            verify(stem,data['eye'],999,k)
            assert not data['eye']['call']
        for arm in ('common','independent','last'):
            if arm not in data: continue
            assert len(data[arm])==24
            for case in data[arm]: verify(stem,case,199,k)
            print(stem,arm,sum(c['call'] for c in data[arm]),
                  sum(c['rotate'] for c in data[arm]) if stem=='partial' else '')
    restored=read('restore')
    for arm in ['common','independent']:
        assert len(restored[arm])==24
        for c in restored[arm]:
            n,f,d=c['totals']
            assert list(map(sum,zip(*c['observed'][1])))==[n,f,f-d]
            assert sum(c['sizes'].values())==199
            assert c['call']==(n>0 and min(f,d)>0 and decision(c['hits'],199,2))
        print('restored',arm,sum(c['call'] for c in restored[arm]))
    sizes=[p.stat().st_size for p in OUT.iterdir()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))

if __name__=='__main__': run()
