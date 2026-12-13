"""Cross-check compact receipts and independently verify the mixed W3 certificate."""
import json
from hashlib import sha256
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/work/W117'))
from screen import read_eyes,BOOKS,PANELS
OUT=ROOT/'results/work/W587'


def receipt(stem):
    return json.loads((OUT/(stem+'.json')).read_text())


def w3(y):
    # Candidate role pairs are undirected. Either end may be the flag.
    # This cover bounds their maximum disjoint packing without a solver.
    cover={37,48,38,8,69,33,22,43,44,73,81,54,40,41,50,51,76,11,66}
    assert len(y)==122 and len(set(y))==65
    eligible=set()
    for a in set(y):
        for b in set(y)-{a}:
            if all(y[j-1]==b for j in range(1,len(y)) if y[j]==a):
                assert a in cover or b in cover
                eligible.add(a)
    assert len(eligible)==29 and len(cover)==19
    assert {v for v in set(y) if y.count(v)==1}<=eligible
    for q in range(1,66):
        for extras in range(123-q):
            complete=max(q+extras-2,0)
            distinct=max(q-2,0)
            width=q+extras+complete+sum(range(distinct))
            if width>122:continue
            singleton=max(0,q-extras)
            assert 65-q-min(len(cover),len(eligible)-singleton)>=31


def audit(partial=False):
    a,b,hashes=read_eyes()
    chart=sorted({v for row in a.values() for v in row})
    w3([chart.index(v) for v in a['W3'][1:]])
    packet=[a[name][1:] for name in PANELS]
    main=receipt('exact')
    assert a==b and hashes==main['hashes'] and main['panels']==list(PANELS)
    checks=receipt('checks')
    assert len(checks['plants'])==24
    assert all(v[6:8]==[1,0] and v[8]<v[4] for v in checks['plants'])
    for lang in ('EN','FI'):
        assert checks['books'][lang]['sha256']==sha256(BOOKS[lang].read_bytes()).hexdigest()
    d=receipt('distance')['results']
    f=receipt('frontier')
    meta=receipt('metadata')['results']
    shared=receipt('shared')['results']
    switch=receipt('switch')['results']
    exact=main['counts']
    assert len(exact)==8 and all(len(r)==9 for r in exact.values())
    total=0
    for cell,rows in exact.items():
        lang,rule=cell.split('-')
        sw=switch[lang+('-mod5' if '5' in rule else '-exact')]
        for i,row in enumerate(rows):
            width=len(packet[i])
            size=sum(n-width+1 for n in checks['books'][lang]['sizes'])
            total+=size
            assert not row['hits'] and size==row['starts']==d[cell][i]['total']==sw[i]['starts']
            assert size==sum(row['hist'].values())==sum(shared[cell][i].values())
            assert row['maxprefix']==max(map(int,row['hist']))
            full,markers=f['results'][cell][i]
            assert len(full)==len(markers)==width
            assert all(0<u<=v<=k+1 for k,(u,v) in enumerate(zip(full,markers)))
            assert all(v<=u+1 for seq in (full,markers) for u,v in zip(seq,seq[1:]))
            assert max(k+1 for k,v in enumerate(full) if k+1==v)==row['maxprefix']
            best,left,right=[r[0] for r in d[cell][i]['best']]
            cost=meta[cell][i]['best'][0]
            assert best>=max(cost,left,right)>0 and cost>0 and markers[-1]<width
            assert not any(v&2 for _,_,v in meta[cell][i]['hits'])
    assert total==43851164
    draws=receipt('shuffles')['draws']
    assert len(draws)==39
    for draw in draws:
        assert set(draw)==set(exact) and all(len(r)==9 for r in draw.values())
        assert all(n==0 for rows in draw.values() for n,p in rows)
    fdraws=receipt('frontier_shuffles')['draws']
    assert len(fdraws)==39
    for row,pair in zip(draws,fdraws):
        assert max(p for rows in row.values() for n,p in rows)<=pair[0]['longest']
    counts=receipt('markers')['results']
    alpha=receipt('alphabet')['results']
    upper=receipt('unlimited')['results']
    lower=receipt('reverse')['nodes']
    assert len(upper)==len(lower)==6
    for rule,rows in upper.items():
        for i,v in enumerate(rows):
            assert 0<lower[rule][i]<=300000000 and v['complete']
            assert len(set(packet[i]))-len(v['signs'])-len(v['pairs'])==v['best']
            if 'free' in rule:continue
            for lang in ('EN','FI'):
                actual,info=alpha[lang][rule][i]
                assert actual==counts[lang][rule][i] and sum(info['hist'].values())==actual['count']
                if actual['count']:assert min(map(int,info['hist']))>=v['best']
    if not partial:
        raw=receipt('trim_search')['results']
        final=receipt('trim')['results']
        ver=receipt('trim_verification')['rows']
        assert len(raw)==len(ver)==12
        for cell,row in raw.items():
            assert ver[cell]['verified'] and final[cell]['verified']
            for name in ('trim','witness','clock','calls','nodes'):
                assert final[cell][name]==row[name]
            assert [v[:3] for v in final[cell]['exclusions']]==[v[:3] for v in row['exclusions']]
            assert [v[3] for v in final[cell]['exclusions']]==ver[cell]['nodes']
            assert sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()==ver[cell]['source']
            assert all(0<n<=300000000 for n in ver[cell]['nodes'])
        reference={}
        for start,end in ((0,25),(25,39)):
            reference.update(receipt(f'switch_null_{start}_{end}')['draws'])
        assert set(map(int,reference))==set(range(39))
        assert all(set(draw)==set(switch) and all(len(r)==9 for r in draw.values()) for draw in reference.values())
        print('switched controls, upper counts',sum(any(any(r) for r in draw.values()) for draw in reference.values()),
              sum(draw['FI-exact'][0]>0 for draw in reference.values()))
        assert receipt('distance_replay')['verified']==total
    allocated=sum(p.stat().st_size for p in OUT.iterdir())
    assert allocated<5*2**20 and all(p.stat().st_size<2**20 for p in OUT.iterdir())
    print('PASS',total,'placements, W3 mixed certificate,',allocated,'bytes', 'except pending trims' if partial else 'complete')


if __name__=='__main__':audit('--partial' in sys.argv)
