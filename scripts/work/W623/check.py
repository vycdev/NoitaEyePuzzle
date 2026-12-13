"""Reconcile auxiliary receipts. Does not read the fresh gate or its seed."""
import ast
from collections import Counter
from draws import *


def result(name):
    return read(OUT/(name+'.json'))


def verify():
    for path in running.Path(__file__).parent.glob('*.py'):
        ast.parse(path.read_text())
    windows=result('windows')['bands']
    assert sum(x['starts'] for x in windows.values())==249398
    assert sum(sum(x['eligible']) for x in windows.values())*4032==9039631104
    for name,row in windows.items():
        assert not row['pairs'][0]
        assert all(not x['counts'].get('cap') for x in row['feasibility'])
        gaps=[x[0] for x in result('margin')['results'][name]['cases']]
        assert abs(min(gaps)+result('score')['results'][name]['actual'])<1e-6
    assert all(x>0.01 for x in result('age')['gaps'])
    assert len(result('damage')['stats']['results'])==256
    assert max(x[1] for band in result('tight')['results'] for x in band)==151
    totals=Counter()
    for r in result('initial')['results'].values():
        totals.update(r['totals'])
        assert all(v['result']['agreement'] for v in r['examples'])
    assert totals==Counter(exact=13276,wrong=3107,abstain=1)
    census={}
    for phase in ('trails','pruned','merge','assign'):
        for i,p,q,n,*info in result(phase)['results']:
            key=(i,p,q,n)
            if info[0]!='cap' and key in census and census[key] is not None:
                assert info==census[key]
            if info[0]!='cap': census[key]=info
            else: census.setdefault(key,None)
    assert len(census)==407 and sum(x is None for x in census.values())==11
    assert result('last')['empties']==[2,7]
    census[1,8,2,29]=[-1,0,0]
    positives=set()
    for i in [0,1]:
        for row in result('exist'+str(i))['results']:
            if row['matched']:
                positives.add((i,row['p'],row['q'],29))
        for row in result('factor'+str(i))['results']:
            key=(i,row['p'],row['q'],29)
            if row['capped']:continue
            summary=[row['maximum'],row['leaves'],row['matched']]
            assert census[key] is None or census[key]==summary
            census[key]=summary
    assert len(positives)==10
    assert all(key in positives or v is not None for key,v in census.items())
    assert len(positives|{k for k,v in census.items() if v and v[2]})==115
    probs=[]
    for i,p in enumerate((31,47,39,8)):
        eligible=[v for (j,a,b,n),v in census.items() if i==j and p==a and n==29]
        assert len(eligible)==1
        probs.append(eligible[0][2]/(result('products')['results'][i]['lower']-1))
    assert max(probs)<4.19e-76
    print('Checks passed. Exact counts',sum(v is not None for v in census.values()),'of 407.')
    print('All-letter upper bounds',probs)


if __name__=='__main__':verify()
