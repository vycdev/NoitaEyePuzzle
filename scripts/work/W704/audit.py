"""Small cross-driver audit. Uses only named receipts and W704 packet checks."""
import json
from itertools import product
from math import comb
from core import OUT,STOPS,POLICIES,TARGETS,packet,frame,save


def read(stem):
    return json.loads((OUT/(stem+'.json')).read_text())


def main():
    wire=packet()
    for c in (1,3):
        rows,p=frame(wire,c)
        assert all(x!=last for r in rows for x,last in zip(r,[p]+r))
        assert set().union(*map(set,rows))==set(range(83))
    base=read('primary')
    cells=[(s,c,*flags) for s,c,flags in product(STOPS,(1,3),POLICIES)]
    assert [tuple(r[k] for k in ('stop','start','offset','skip')) for r in base['rows']]==cells
    assert tuple(base['targets'])==TARGETS
    total=0
    for row in base['rows']:
        assert row['subsets']['nodes']==[1]*3 and not row['subsets']['uncovered']
        for name in ('interval','subsets'):
            assert row[name]['yes']==[False]*3 and row[name]['eligible']=={'1':83}
            total+=row[name]['checked']
    recheck=read('recheck')
    assert recheck['confirmed_no']==144 and recheck['comparisons']==total
    for c in ('1','3'):
        a=read('relax')[c]
        d=read('clauses')['1_'+c]
        assert a['counts']==d['sizes']=={'0':1,'1':83}
        assert not a['capped'] and not d['capped']
        assert a['represented']==d['represented']==str(2**83)
        assert a['pairs_consume_skip']==[0,0]
        assert read('clauses')['0_'+c]['capped'] and read('dynamic')[c]['capped']
    assert sum(r['capped'] for k,r in read('coeff').items() if '_' in k)==4
    m=read('mixed')['cases']
    w=read('weights')['cases']
    direct=read('exhaust')['cases']
    assert len(direct)==48
    assert [tuple(r['key']) for r in m]==[tuple(r['key']) for r in w]==cells
    for r,ind in zip(m,w):
        k=r['key']
        assert not any(v['unknown'] for v in (r['mixed'],r['carry'],ind))
        assert not r['carry']['eligible']
        assert set(r['mixed']['eligible'])<=set(['2'])
        assert ind['pair_count']==r['mixed']['eligible'].get('2',0)<=2
        expected=comb(83,2) if k[3] else (1<<83)-84
        assert int(ind['represented'])==256*expected
        for menu in ('subsets','intervals'):
            entry=next(d for d in direct if d['key']==k and d['menu']==menu)
            assert entry['carry']==83
            assert entry['mixed']==83+(ind['pair_count'] if menu=='subsets' else 0)
    print('Primary, all-size reset, continuous and mixed counts agree.')
    summary=dict(primary_trials=total,primary_no=144,
                 mixed_pair_total=sum(r['pair_count'] for r in w),
                 mixed_pair_schedule_total=sum(r['pair_schedules'] for r in w),
                 mixed_weighted_total=str(sum(int(r['represented']) for r in w)),
                 carry_nodes=sum(sum(r['carry']['nodes']) for r in m),
                 mixed_nodes=sum(sum(r['mixed']['nodes']) for r in m),
                 weighted_nodes=sum(r['nodes'] for r in w))
    # Original menus under weaker selector laws must still fail by
    # cardinality. Ignore anything inferred only from a capped run.
    weak=read('menus')['cases']
    assert len(weak)==12
    for v in weak:
        assert v['counts']['1']==83
        assert all(int(k)>57 or int(k)==1 for k in v['counts'])
    colors=read('colors')['cases']
    assert len(colors)==6
    for v in colors:
        assert v['excess']==0 and v['sizes']['1']==83
        assert v['pairs']['consume']==v['sizes']['2']
        if not v['stop']:
            assert v['pairs']==read('live')[str(v['c'])]['pairs']
            assert v['pairs']==read('parity')[str(v['c'])]['pairs']
    advanced=read('origins')['cases']
    assert [r['key'] for r in advanced]==[list(k) for k in product((9,82),(1,3),(0,1))]
    for r in advanced:
        assert not r['unknown'] and set(r['counts'])=={'2'}
        assert max(r['maxima'])<=20_000_000
    summary['variable_origins_nodes']=[sum(r['calls'][i] for r in advanced) for i in (0,1)]
    summary['variable_origins_max_pool']=2
    summary['minimum_groups_by_size']=42
    for v in ('majority','split','live','parity','starts'):
        record=read(v)
        assert all(str(c) in record for c in (1,3))
        summary[v+'_caps']=[record[str(c)].get('caps',record[str(c)].get('capped')) for c in (1,3)]
    save('audit.json',summary)
    print(summary)


if __name__=='__main__':
    main()
