"""Reconcile W637 receipts after both control arms finish."""
from audit import get
from replay import OUT,prefix,source,read,tokens
from statistics import median

def verify():
    screen=get('screen')
    assert screen['obs']==0 and screen['words']==source()
    assert sum(screen['lengths'])==1018
    for m in range(2):
        a=screen['modes'][m]
        assert a['placements']==403864 and not a['hits'] and len(a['plants'])==24
        assert a['transfer']['qualifies'] and a['deleted']['qualifies']
        for k,r in zip(('A','B'),get('replay')['modes'][m]):
            assert not r['hits'] and sum(r['counts'].values())==403864
            assert max(map(int,r['counts']))==a[k]['best']
        assert get('packed_check')['checks'][m]['counts'][-1]==0
        assert get('contexts')['whole'+str(m)]['local']==0
        assert get('contexts')['lines'+str(m)]['hits']==0
        assert get('book')['results'][m]['counts']=={}
        assert all(not get('quotes')[arm+str(m)]['qualified'] for arm in ['crop','bare','words'])
        assert all(not d['counts']['subsequence'] for k,d in get('spread').items() if k.startswith(str(m)+'-'))
        assert get('check_erase')['modes'][m]['verified']==get('erasure')['results'][m*2]['grades'][2]['best']
        assert not get('diversity')['stats'][m]['passed'].get('frequency')
    for k in ('N','text'):
        assert screen[k]==dict(hist={'0':999},tail=1.0)
    assert len(get('gap')['results'])==144 and all(r[3]==[129]*3 for r in get('gap')['results'])
    assert not get('anchor')['6-6']['exact'] and len(get('audit')['anchors'])==30
    for a,b in zip(get('words')['results'],get('words_check')['results']):
        assert a['byAnchor']==b['byAnchor'] and sum(k for n,k in a['byAnchor'])==a['good']
    for k in ('condition','scramble'):
        d=get(k)
        assert len(d['values'])==999 and d['free']==get('audit')['free']
        assert d['obs']==sum(r['total'] for r in get('metrics')['modes'])
        assert d['upper']==(1+sum(z>=d['obs'] for z in d['values']))/1000
        assert d['bounds']==[min(d['values']),median(d['values']),max(d['values'])]
        assert d['ties']==d['values'].count(d['obs']) and d['zero']==d['values'].count(0)
    d=get('omit');rows=read()
    for m in range(2):
        assert d['forward'][m]['best']==d['independent'][m]['best']
        for direction in ['forward','independent']:
            p,i,ix,q,j,jx=d[direction][m]['first']
            assert p!=q and ix==sorted(set(ix)) and jx==sorted(set(jx))
            assert set(range(12,16))<=set(ix) and set(range(4))<=set(jx)
            a,b=[tokens(w,m) for w in source()]
            t=[a[k] for k in ix]+[b[k] for k in jx]
            z=rows[p][i:i+len(ix)]+rows[q][j:j+len(jx)]
            assert prefix(t,z)==len(t)==d[direction][m]['best']
            assert sum(b[k] in {a[h] for h in ix if h<12 or h>=18} for k in jx if k>=6)>=2
    for arm in ['deletionM','deletionText']:
        primary=get(arm)
        check=get(arm+'_check')
        assert len(primary['values'])==999 and len(check['values'])==24
        assert primary['exceed']==sum(r[0] for r in primary['values'])
        assert primary['values'][:24]==check['values']
    files=list(OUT.glob('*.json'))
    sizes=[p.stat().st_size for p in files]
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    print(len(files),'receipts, bytes',sum(sizes),'largest',max(sizes))

if __name__=='__main__':verify()
