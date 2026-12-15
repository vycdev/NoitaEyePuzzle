"""Audit all compact W814 receipts, without running a search. Run with -B and asserts on."""
from collections import Counter
import itertools as it
import json
from math import comb
from pathlib import Path
from statistics import median

base=Path(__file__).resolve().parents[3]/'results/work/W814'
sizes={}
packets=['label'+str(i) for i in range(8)]+['head'+str(i) for i in range(8)]+['eye']
laws=list(it.product(range(6),[1,3]))

def load(stem):
    p=base/(stem+'.json')
    sizes[stem]=p.stat().st_size
    assert sizes[stem]<1<<20
    return json.loads(p.read_bytes())

def costs(p,name):
    assert set(p)==set(packets)
    def total(v):
        x=v['cpu']
        return sum(x) if type(x)==list else x
    c=sum(total(p[k]) for k in packets[:-1])
    e=total(p['eye'])
    assert c<600 and e<1500
    print(name,round(c,4),round(e,4))
    return c,e

def primary():
    t=load('tiny')
    assert t['confirmed']
    for n,L in [(3,3),(4,2)]:
        row=t['counts'][str(n)]
        assert row['cases']==(6 if n==3 else 24)**2*(n-1)*n**(L*2)
        assert row['cases']==sum(row.get(x,0) for x in ('earlier','current','size','pass'))
        assert row['yes1']>row['pass']==row['yes0']>0
    p=load('practice')
    assert p['packets']==len(p['details'])==48
    assert Counter(row[0] for row in p['details'])=={0:24,1:24}
    assert all(r[8]>=2 and r[9] and len(r[10])==4 for r in p['details'])
    for k,data in p['x4'].items():
        sample=sorted(int(v) for v,c in data['hist'].items() for _ in range(c))
        assert len(sample)==2000 and median(sample)==data['median']==int(k[-1])
        assert sum(x<=4 for x in sample)==data['by4']
    ll=load('literal')
    assert p['unmarked']==ll['unmarked'] and ll['min_distance']>4
    costs(ll['packets'],'literal')
    for rec in ll['packets'].values():
        assert rec['total']==rec['full']==984*83*32 and rec['unique']==2581888
        assert not rec['hits']
    groups=load('literal_cells')
    assert len(groups)==48
    ear=ll['packets']['eye']
    assert ear['first']==sum(sum(g['outside']) for g in groups)
    assert ear['max']==max(max(g['best']) for g in groups)
    for i,g in enumerate(groups):
        assert sum(g['fill'])==g['fill'][-1]==g['full']==g['total']==82*83*8
        assert len(g['fill'])==1+(30 if (i//2)%2 else 27)
        assert sum(g['stop'].values())==9*g['full']
        assert sum(g['outside'])==g['stop']['0']
        assert max(g['best'])==max(map(int,g['stop']))
        assert not (g['all'] or sum(g['whole']))
    dec=load('decision')['packets']
    costs(dec,'decisions')
    for rec in dec.values():
        for arm in ['permanent','visit']:
            x=rec[arm]
            assert x['cap']==0 and sum(x['failure_t'].values())==sum(x['reason'].values())==984
            assert min(map(int,x['failure_t']))>=0 and max(x['max_split'])<=500000
    rows=load('decision_cells')
    assert [r[:3] for r in rows]==[[m,f,d] for m,f in laws for d in range(1,83)]
    for _,_,_,a,b,c,d in rows:
        assert 0<=a[1]==b[1]<=c[1]==d[1]<12
    assert sum(r[3][1]<r[5][1] for r in rows)==dec['eye']['longer_with_fresh']
    for arm,j in [('permanent',3),('visit',5)]:
        v=dec['eye'][arm]
        assert v['failure_t']==Counter(str(r[j][1]) for r in rows)
        assert v['reason']==Counter(r[j][0] for r in rows)
        assert v['splits']==[sum(r[i][2] for r in rows) for i in (j,j+1)]
        assert v['max_split']==[max(r[i][2] for r in rows) for i in (j,j+1)]

def coverage():
    reach=load('reach')
    assert reach['tiny']==419904 and reach['plants']==reach['unsafe']==48
    costs(reach['packets'],'reach')
    for name,p in reach['packets'].items():
        for stage,n in [('all',12*83**2),('primary',984)]:
            v=p[stage]
            residual=int(stage=='all' and name=='label2')
            assert v['open']==residual and v['minimum']==(36 if residual else 38) and v['cells']==n
            assert all(sum(x.values())==n for x in v['clocks'])
            assert [x.get('-1',0) for x in v['clocks']]==[0,0,residual]
    c=load('condition')
    assert c['formula']==[0,32] and c['depth']==5
    assert len(c['bounds'])==5 and all(sum(v.values())==512 for v in c['bounds'])
    assert c['bounds'][0]=={'36':32,'38':480} and c['bounds'][-1]=={'38':512}
    rows=load('reach_core')
    assert len(rows)==984 and all(0<=a<=b<=c and n>=38 for a,b,c,n,_,_ in rows)
    assert [Counter(str(x[i]) for x in rows) for i in range(3)]==reach['packets']['eye']['primary']['clocks']
    one=load('single')
    assert one['tiny']==26244 and one['practice']==432
    for stage,total in [('offset',8856),('additional',735156)]:
        costs(one[stage],stage)
        for p in one[stage].values():
            assert not (p['full'] or p['caps'])
            assert p['cells']==sum(p['hist'].values())==total
            assert max(map(int,p['hist']))==max(p['longest']) and max(p['maxsplit'])<=500000
    single=load('single_depths')
    x=one['offset']['eye']
    assert Counter(map(str,single))==x['hist']
    assert [max(single[i::9]) for i in range(9)]==x['longest']

def changing():
    multi=load('multi')
    assert multi['tiny']==650 and multi['practice']==48
    m=multi['3']
    costs(m,'three')
    pilot=load('multi_pilot')['3']['label0']
    assert pilot['direct']==m['label0']['direct'] and not pilot['open']
    r=load('refine')
    assert r['tiny']==324 and r['supplied']==12
    costs(r['packets'],'refine')
    for key in packets:
        cells=m[key]['cells']
        assert [(a,f) for a,f,_,_ in cells]==laws
        assert all(sum(hist)+x==comb(82,3) for _,_,x,hist in cells)
        assert sum(hist[0] for _,_,_,hist in cells)==m[key]['direct']
        re=r['packets'][key]['results']
        assert len(re)==sum(z[2] for z in cells)==m[key]['open']
        assert Counter((a,f) for a,f,_,_ in re)==Counter({(a,f):x for a,f,x,_ in cells if x})
        for a,f,ds,steps in re:
            assert steps[-1][1]==[0,0] and max(steps[-1][2])<=500000
            assert ds==sorted(set(ds)) and len(ds)==3
    assert [z[:2]+z[2] for z in r['packets']['eye']['results']]==load('multi_open3')
    u=load('universal')
    costs(u['packets'],'universal')
    assert u['tiny']==[60416,1121] and sum(z['tested'] for z in u['laws'])==26
    assert all(not x[3] for x in u['packets']['eye']['cells'])
    ent=load('entry')
    assert ent['tiny']==[2400,1215] and ent['supplied']==48 and ent['eligible']==6
    costs(ent['packets'],'entry')
    for k,x in ent['packets'].items():
        assert len(x['cells'])==12 and all(max(v[-2:])<=500000 for v in x['cells'])
        assert any(type(v[3])==int for v in x['cells'])
        assert sum(v[3]==0 for v in x['cells'])==sum(v[3] for v in u['packets'][k]['cells'])
    print('entry',Counter(v[3] for z in ent['packets'].values() for v in z['cells']))

def short():
    bounded=load('minimum')
    opt=load('shortest')
    assert bounded['tiny']==32 and bounded['candidates']==2621 and opt['candidates']==12580
    costs(bounded['packets'],'rectangle')
    costs(opt['packets'],'unrestricted prefixes')
    p=load('proof')
    costs(p['packets'],'standalone')
    assert len(p['base'])==12 and all(sum(x.values())==82 for x in p['base'])
    assert sum((Counter(x) for x in p['base']),Counter())==p['packets']['eye']['counts']
    assert not p['packets']['eye']['counts'].get('possible')
    for k in packets:
        b=bounded['packets'][k]
        x=opt['packets'][k]
        assert x['status']=='proved' and b['status']!='cap'
        assert max(b['maximum']+x['maximum'])<=500000
        assert b['status']=='none' or sum(x['lengths'])<=sum(b['lengths'])
        assert sum(p['packets'][k]['counts'].values())==984
        if not p['packets'][k]['counts'].get('possible'): assert sum(x['lengths'])<=20
    assert opt['packets']['eye']['lengths']==[11,0,0,0,9,0,0,0,0]
    lower=load('lower')['packets']
    costs(lower,'lower proof')
    for k,j in lower.items():
        plan=opt['packets'][k]['lengths']
        n,m=sum(plan),sum(bool(i) for i in plan)
        assert j['n']==n and j['m']==m and j['maximum']<500000
        assert j['count']==comb(n+8,9)+sum(comb(9,r)*comb(n-1,r-1) for r in range(1,m))
    assert lower['eye']['distinct']==584 and lower['eye']['count']==6906909

def generalized():
    for stage,n in [('stride',82*comb(83,2)),('affine',comb(83**2,2)+1)]:
        data=load(stage)
        assert data['practice']==48
        p=data['packets']
        costs(p,stage)
        for rec in p.values():
            assert [(r[0],r[1]) for r in rec['cells']]==laws and not rec['remaining']
            assert all(sum(r[2:])==n and not r[-1] for r in rec['cells'])
        print(stage,list(map(sum,zip(*p['eye']['cells'])))[2:])
    rp=load('replay')
    assert rp['tiny']==data['tiny']==[287712,26064]
    costs(rp['packets'],'affine replay')
    for k in packets:
        z=rp['packets'][k]['cells']
        assert len(z)==12
        for r,q in zip(z,p[k]['cells']):
            assert r[:3]==q[:3] and sum(r[2:7])==n and not (r[5] or r[6])
            assert r[8]<=500000
    print('replay',list(map(sum,zip(*rp['packets']['eye']['cells'])))[2:7])
    sp=load('sparse')
    assert sp['tiny']==[78732,6414] and sp['supplied']==48
    costs(sp['packets'],'sparse')
    for k,z in sp['packets'].items():
        assert [(r[0],r[1]) for r in z['cells'] if r[2]==5]==laws
        for m,f in laws:
            rows=[r for r in z['cells'] if r[:2]==[m,f]]
            assert [r[2] for r in rows]==([5,4] if rows[0][3]==-1 else [5])
            for _,_,_,code,split,dead,bank,mark,pair,t,visits in rows:
                assert dead==bank+mark+pair and visits>=split
                assert (code==0 and split+1==dead) or (code==-1 and split==500000)
        if k=='eye': print('sparse',Counter((r[2],r[3]) for r in z['cells']))

if __name__=='__main__':
    primary()
    coverage()
    changing()
    short()
    generalized()
    assert sum(sizes.values())<5<<20
    print(len(sizes),'receipts',sum(sizes.values()),'bytes, largest',max(sizes.values()))
