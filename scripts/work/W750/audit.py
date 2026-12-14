"""Cross-receipt checks and block certificates. Reads only named W750 receipts."""
from collections import Counter
import json
from fractions import Fraction as F
import random
from model import S,P,M,OUT,Budget,base,save,MENU,sha
from prescribed import TABLE
from shared import cover
from mixed_domain import extra
from coverage import Occurrences
from bisect import bisect_left
from deal_domain import convert


def receipt(name):
    return json.loads((OUT/(name+'.json')).read_text())


def blocks():
    # Keep one definitely present draw per label per aligned half-window.
    # A vertex exactly on a threshold is counted only in the high bin.
    yes=[]
    prior=cover(False,yes)
    added,other=extra(False)
    assert prior['horizon']<=13037 and added['horizon']<=13037
    engine=Occurrences([TABLE*pow(M,-j,P)%P for j in range(17000)])
    count=0
    shapes=[v for v,l,r in yes]+[v for k,v,l,r in other]
    for v in shapes:
        shape=convert(v)
        for start in range(2048,14337,2048):
            for keys,entries in engine.index:
                i=bisect_left(keys,start)
                while i<len(keys) and keys[i]<start+2048:
                    _,x,c,bit=entries[i]
                    if all((a*x+b*P>=d*c)==bool(bit) for a,b,d in shape):
                        break
                    i+=1
                else:
                    raise AssertionError('no definite label')
                count+=1
    return dict(pieces=len(shapes),aligned=7,guaranteed=count)


def check():
    b=Budget()
    c0=base.check_deal()['c0']
    primary=receipt('eye')
    assert primary['deal']['c0']==c0 and primary['cells']==[list(v) for v in MENU]
    assert Counter(map(len,primary['layers']))=={0:468,1:12}
    assert not primary['survivors']
    assert receipt('past')['results']==receipt('future')['results']
    rng=random.Random(750)
    controls=receipt('null')['trials']
    assert [x for x,v in controls]==[rng.randrange(1,P) for _ in range(999)]
    assert [v[1] for v in receipt('controls')['plants']]==[rng.randrange(1,P) for _ in MENU]
    assert sum(h-l+1 for _,r in controls for i,l,h in r)==receipt('null_forward')['inside']
    flex=[receipt('flex'+str(j))['rows'] for j in (0,1)]
    common=[receipt('matched'+str(j))['screen'] for j in (0,1)]
    overlap=Counter()
    for j,(x,hit) in enumerate(controls,1):
        assert all(v[j][0]==x for v in flex+common)
        assert flex[0][j][1]==flex[1][j][1] in (0,1)
        assert len(common[0][j])==len(common[1][j])
        assert all(w[j][3]==0 for w in common)
        overlap[f'{int(bool(hit))}{flex[0][j][1]}{int(len(common[0][j])>5)}']+=1
    assert receipt('changes')['depths'].count(0)==458
    assert receipt('assignments')['minimum']=={str(r['id']):r['cost'] for r in receipt('changes')['hits']}
    assert receipt('partition')['tests'][0]['ranked']==578
    regions=receipt('regions')['results']
    mixed=receipt('mixed_segment')['regions']
    assert len(mixed)==8
    for i,spans in mixed.items():
        assert spans==[[u['lo'],u['hi'],*u['open'],u['simplest']] for u in regions[i]['components']]
    assert receipt('orders')['checks']==receipt('witnesses')['stats']['starts']
    assert receipt('mixed_domain')[0]['areas']==receipt('mixed_domain')[1]['areas']
    assert receipt('mixed_domain')[0]['areas']['31']==receipt('shared')[0]['area']['5']
    scopes=receipt('outcomes')['cases']
    assert all(c['earliest']==[12] for c in scopes[1:])
    x=S*pow(M,12,P)%P
    assert (71*x+P//2)//P==20
    for c in scopes[1:]:
        for v in c['examples']:
            a,off=map(F,v['point'])
            assert int((71+a)*x/P+off)==19
    assert receipt('shared_orders')['counts'][0][3:]==[464047,471669,483158]
    cert=blocks()
    print(overlap,cert,b.report())
    save('audit',dict(overlap=overlap,blocks=cert,time=b.report()))


if __name__=='__main__':
    check()
