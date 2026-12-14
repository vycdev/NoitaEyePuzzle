"""Reconcile the compact receipts, assertions and budget. No new searches."""
from run import *

def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def canonical(packet):
    ids={}
    return tuple(tuple(ids.setdefault(y,len(ids)) for y in row) for row in packet)

def verify():
    pk=inputs()
    print('trace aliases',len(set(map(canonical,pk.values()))),sum(sum(map(len,v)) for v in pk.values()))
    v=sum(math.comb(82,m) for m in range(2,57))
    for stem in ('eyes','relax'):
        d=read(stem)['cells']
        assert set(d)==set(tag(*x) for x in menu())
        for row in d.values():
            assert row['spent']<=CAP
            assert len(row['detail'])==55 and sum(a[7] for a in row['detail'])==v
            assert len(row['decisions'])==6 and all(a[2] is False for a in row['decisions'])
        audit=read('audit')[stem]
        print(stem,'total & max charged',sum(r['spent'] for r in d.values()),max(r['spent'] for r in d.values()),
             'legal',[(m,sum(r['detail'][m-2][-1] for r in d.values())) for m in range(2,5)],
             'counts',[sum(t) for t in zip(*[a for r in d.values() for a in r['detail']])],
             'union',max(a[3] for r in d.values() for a in r['decisions']),
             'minima',Counter(a['minimum'] for a in audit.values()))
        assert all(r['minimum']>37 for r in audit.values())
    z=read('table')['cells']
    for q,g in z.items():
        assert len(g)==36 and all(not r['cap'] and r['volume']==v and all(y[1] is False for y in r['cover']) for r in g.values())
        print('table',q,max(r['union'] for r in g.values()),max(r['branches'] for r in g.values()))
    size=read('size')
    assert len(size['cells'])==55 and all(len(g)==36 and all(x[-1] is not None for x in g.values()) for g in size['cells'].values())
    assert all(not x['missing'] and all(z[0] is False for z in x['cover']) for x in size['union'].values())
    print('q=m',[(m,sum(x[-1] for x in g.values()))for m,g in size['cells'].items()if any(x[-1] for x in g.values())])
    first=read('binary')['cells']
    print('first caps',sum(r['cap'] for r in first.values()))
    for stem in ('excess','functions'):
        for group in ([''] if stem=='excess' else ['before','after']):
            a=[v0 for k,v0 in read(stem)['cells'].items() if k.startswith(group)]
            assert len(a)==12 and all(not x['cap'] and x['volume']==v and x['shared'][0]<8 for x in a)
            print(stem,group,'shared',Counter(r['shared'][0]for r in a),'private',Counter(r['private'][0] if r['private'] else '-' for r in a),
                  'max nodes',max(r['nodes'] for r in a))
    c0=read('clique')
    for m,b in [(2,16),(3,7),(4,4)]:
        for k,r in read('tapes')['cells'].items():
            report=c0[k][str(m)]
            assert report[0]=='OK' and int(report[4])<=b and int(report[1])==r[m-2][3]
            assert int(report[6])+r[m-2][0]<CAP
        print('clique',m,[sum(int(r[str(m)][j])for r in c0.values())for j in [1,2,6,8,9,10]])
    for stem in ('degree','rings'):
        a=read(stem)['cells']
        assert len(a)==24 and not any(x.get('cap',x.get('capped')) for x in a.values())
        for kind in 'HJ':
            group=[v for k,v in a.items() if k.endswith(kind)]
            if stem=='degree':
                print(kind,'degree',[(m,sum(x['counts'].get(m,0)for x in group))for m in '567'])
            else:
                print(kind,'ring',sum(x['orders'] for x in group),[sum(sum(v['sizes'][j].values())for v in group)for j in (0,1)])
    sub=read('restrict')['cells']
    assert len(sub)==12 and all(v['upper']<45 for v in sub.values())
    print('nonempty reservations',Counter(r['extra']for v in sub.values()for r in v['details']))
    for stem in ('blocks','private_clocks'):
        z=read(stem)
        entries=[r for b in z['batches'] for r in b['cells'].values()]
        assert all(not r[1] and r[3]<CAP for r in entries)
        assert z['cells']==sum(r[0] for r in entries)==36*(3486 if stem=='blocks' else 6889)
        print(stem,z['cells'],[sum(t)for t in zip(*entries)],'max nodes',max(r[3]for r in entries))
        if stem=='blocks':assert not any(v['bound']for v in z['union'].values())
        else:
            assert max(v['excess'] for v in z['all'].values())<8
            print('distinct groups',sum(sum(v['sizes'].values()) for v in z['all'].values()))
    simple,arcs,last=[read(k)['cells'] for k in ('choice','arcs','long')]
    assert len(simple)==len(arcs)==90
    for i in '123':
        g=[last[k] if r['cap'] else r for k,r in arcs.items() if k[0]==i]
        assert all(not x['cap'] and not x['uncertain'] and x['union']<46 and x['volume']==v for x in g)
        print('choices',i,len(g),[sum(r['cap'] for k,r in d.items()if k[0]==i)for d in (simple,arcs,last)],
              'union',max(r['union']for r in g),'max pool',max(int(m)for r in g for m in r['sizes']))
    for k,r in simple.items():
        if not r['cap']:assert r['sizes']==arcs[k]['sizes']
    for f in ('choice','arcs','long'):
        print(f,read(f)['seconds'])
    for f in ('panels','prices'):
        z=read(f)
        for n in (3,4,5):
            r=[x for v in z['cells'].values() for q,x in v.get('subsets',v).items()if len(q)==n]
            if r:print(f,z['seconds'],n,len(r),sum(v[0]==82 for v in r),sum(v[0]<45 for v in r),max(v[0]for v in r if v[0]<82))
    sub=read('prices')['cells']
    assert len(sub)==36
    for rows in sub.values():
        for q in itertools.combinations(range(9),4):
            bound,nodes,prunes,us=rows[''.join(map(str,q))]
            assert bound<=40 and nodes<=CAP and prunes>=0
    partial=read('panels')['cells']
    triples=Counter(min(partial[k]['subsets'][q][0],x[0]) for k,v in sub.items()
                    for q,x in v.items() if len(q)==3)
    assert sum(triples.values())==336 and sum(t for b,t in triples.items() if b<45)==304
    assert (triples[82],triples[45],triples[46])==(29,1,2)
    files=list(OUT.glob('*.json'))
    lengths=[p.stat().st_size for p in files]
    assert max(lengths)<1048576 and sum(lengths)<5242880
    print('bytes',len(files),sum(lengths),max(lengths))

if __name__=='__main__':verify()
