"""Check the combined coverage and the saved size limits, without rerunning searches."""
import itertools as it
import json
from pathlib import Path

OUT=Path('results/work/W689')


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def table(name,n):
    data=read(name)
    assert all(len(r)==len(data['fields']) for r in data['rows'])
    rows={tuple(r[:n]):dict(zip(data['fields'],r)) for r in data['rows']}
    assert len(rows)==len(data['rows'])
    return rows


def main():
    stops=range(9,83)
    base=set(it.product(stops,[1,3],[0,1]))
    spread={(*k,size) for k in base for size in (27,30)}
    full={(*k,size,layout) for k in base for size,layout in
          [(27,0),(30,0),(37,0),(27,1),(30,1)]}
    one=table('shared',5)
    two=table('tight',4)
    three=table('residual',4)
    banks=table('reinforce',3)
    assert set(one)==full and set(two)==spread and set(banks)==base
    assert all(v['dec_unsupported']==v['inc_unsupported']==0 for v in banks.values())
    for r in banks.values():
        for prefix,roots in [('inc_',128),('dec_',1)]:
            assert r[prefix+'nodes']+roots==2*r[prefix+'leaves']
            assert 0<=r[prefix+'missing']<=r[prefix+'leaves']
    for group in (one,two,three):
        for v in group.values():
            assert v['leaves']==sum(v['clocks'].values())
            assert v['nodes']+1==2*(v['leaves']+v.get('unresolved',0)+v.get('open',0)+v.get('compatible',0))
            assert all(v['start']<=int(t)<v['start']+(96 if group is three else 48) for t in v['clocks'])
    remaining={k for k in full if one[k]['unresolved']}
    assert all(k[-1]==1 for k in remaining)
    needed={k[:-1] for k in remaining if two[k[:-1]]['open'] or two[k[:-1]]['compatible']}
    assert set(three)==needed
    still=[k for k,r in three.items() if r['open'] or r['compatible']]
    print('shared declarations, first open, second open, final open:',len(full),len(remaining),len(needed),still)
    print('residual leaves, maximum depth, latest c:',sum(r['leaves'] for r in three.values()),
          max(r['depth'] for r in three.values()),max(int(t) for r in three.values() for t in r['clocks']))
    arrays=[entry for stop in (9,82) for entry in read('choices'+str(stop)).values()]
    assert len(arrays)==336
    assert all(not x['paths'] and not x['packets'] and len(x['panels'])==9 for x in arrays)
    assert all(not p['paths'] and not p['reads'] and 0 in p['choices'] for x in arrays for p in x['panels'])
    names='aliases choices9 choices82 controls cover openings reinforce residual shared tight trial width'
    sizes=[(OUT/(name+'.json')).stat().st_size for name in names.split()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('result files, max, total:',len(sizes),max(sizes),sum(sizes))


if __name__=='__main__':
    main()
