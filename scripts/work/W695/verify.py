"""Independent reductions of the compact receipts. No search."""
import json
from collections import Counter
import hashlib
from rewind import OUT, S, P, save


def load(name):
    return json.loads((OUT/(name+'.json')).read_text())


def partial():
    ref=load('period')
    x=load('chunk0')
    truth=load('uniform')
    got=x['probes']
    assert x['tiny']==ref['tiny']
    expected={S:truth['obs'], **{k:v for k,*v in truth['terminal_counts']}}
    assert all(expected[int(k)]==v for k,v in got.items())
    digest=hashlib.sha256(json.dumps(sorted(expected.items())).encode()).hexdigest()
    assert digest==ref['probe_sha']
    assert all(ref['masks'][k]>=v for k,v in x['masks'].items())
    assert sum(x['masks'].values())==x['args'][8]==1250000000
    for i,rec in enumerate([x['counts'],ref['cell_and_joint']+[ref['upper_and_squares'],ref['active_hist'],ref['sum_hist_127plus']]]):
        n=x['args'][8] if i==0 else P-1
        assert sum(rec[19])==sum(rec[20])==n
        assert sum(row[1] for row in rec[:16])==rec[16][1]
        assert sum(row[0] for row in rec[:16])==rec[17][1]
        assert rec[18][0]==sum(rec[20][6:])
        assert rec[18][1]==rec[16][1]-sum(k*v for k,v in enumerate(rec[20][:6]))
        assert rec[16][0]==rec[17][0]==n-rec[20][0]
    assert x['counts'][16][2:]==ref['cell_and_joint'][16][2:]
    assert x['counts'][17][2:]==ref['cell_and_joint'][17][2:]
    assert all(ref['cell_and_joint'][i][2]>=x['counts'][i][2] for i in range(16))
    return dict(checked=len(got),compare_digest=digest,independent_endpoints=x['args'][8],
                unfinished=897483646,seconds_limit_for_second_partition=1250,
                complete_verification='UNKNOWN')


def main():
    ctrl=partial()
    main=load('screen')
    cum=load('inplace')
    packet=Counter()
    for data in [main,cum]:
        for key,d,f,tags,panels in data['trials']:
            assert len(panels)==9
            a=len(main['books'][tags[0]])
            assert all(len(main['books'][tag])==a for tag in tags)
            for pt,err in panels:
                assert all(0<=c<a for c in pt)
                if err:
                    assert err[0]==f+len(pt)
                packet[f'{a}_named']+=len(tags)
                packet[f'{a}_full']+=len(tags)*int(err is None)
    tests=load('uniform')['terminal_counts']
    totals=[sum(xs) for t,*xs in tests]
    assert 1+sum(x>=len(main['banks']) for x in totals)==load('uniform')['summary']['sum']['rank']
    assert len({b['unnamed'] for b in cum['banks'].values()})==40
    assert len({w[-1] for w in cum['texts']})==len(cum['texts'])==252
    assert len(main['texts'])==0 and len(main['banks'])==6
    for tag,x in load('slots')['deepest'].items():
        hist=load('slots')['groups'][tag]
        assert len(x[9])==max(int(k[6:]) for k in hist if k.startswith('depth_'))
    regions={}
    for stride in [82,83]:
        info=load('regions'+str(stride))
        cells,decks,limit,cap,n,full,*_=info['totals'][0]
        panels=0
        assert not full and not cap
        grouped={}
        for i in (0,1):
            for a in range(1,38):
                v=sum(z for code,z in info['width'] if code==i*100+a)
                t=sum(z for code,z in info['cut'] if code//10000==i*100+a)
                h=Counter()
                for code,d,z in info['depth']:
                    if code//10==i*100+a:
                        h[d]+=z
                assert v==t and 36*v==sum(h.values())
                panels+=36*v
                if a in (27,30):
                    grouped[f'{i}_{a}']=[v,max(h,default=None)]
        assert panels==n*9
        regions[stride]=dict(cells=cells,depth=max(d for code,d,v in info['depth']),
                             grouped=grouped,trials=panels,seconds=info['seconds'])
    res=dict(control=ctrl,literal=packet,regions=regions)
    print(res)
    save('audit',res)


if __name__=='__main__':
    main()
