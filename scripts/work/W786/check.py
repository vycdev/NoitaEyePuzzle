"""Cross-check compact receipts and print decision, cap and CPU totals."""
from collections import Counter
import json
from pathlib import Path
from statistics import median

OUT=Path(__file__).resolve().parents[3]/'results/work/W786'
FILES='controls fork screen cells late late_cells replay rank_replay free_controls free free_cells complete complete_cells tree arbitrary cover fixed four audit exceptions'.split()


def read(key):
    return json.loads((OUT/(key+'.json')).read_text())


def counts(cases):
    for kind in ['labels','heads','eyes']:
        print(' ',kind,dict(sum((Counter(v) for k,v in cases.items() if k.startswith(kind)),Counter())))


def main():
    sizes=[(OUT/(k+'.json')).stat().st_size for k in FILES]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),'receipts',sum(sizes),'bytes, max',max(sizes))
    controls=read('controls')
    assert len(controls['full'])==144 and all(r[3]>0 and r[4]>0 and r[5]=='cycle' for r in controls['full'])
    for filename,report in [('cells','screen'),('late_cells','late')]:
        cells=read(filename)
        assert len(cells)==2160
        data=read(report)
        assert len(data['packets'])==17
        for mode,expected in [('group',864),('middle',864),('balanced',432)]:
            rows=[v for k,v in cells.items() if k.startswith(mode+'/')]
            assert len(rows)==expected
            for status in ('yes','no','unknown'):
                assert sum(r['status']==status for r in rows)==data['packets']['eyes'].get(mode+'/'+status,0)
            if mode=='group':
                assert all(v['how']=='cycle' and v['status']=='no' and v['first']==max(v['proof']) for v in rows)
                assert read('replay')[filename]['stats']['events']==sum(len(r['proof']) for r in rows)
        print(filename)
        counts(data['packets'])
    free=read('free_cells')
    complete=read('complete_cells')
    tree=read('tree')['eyes']
    assert len(tree)==len(free)==len(complete)==720 and tree.keys()==free.keys()==complete.keys()
    for arm in ['full','late']:
        keys=[key for key in tree if key.startswith(arm+'/')]
        assert len(keys)==360
        both=Counter((not free[k]['open'], tree[k][0], complete[k][0]) for k in keys)
        print('Free clocks',arm,both)
        assert not any(k[2]==1 for k in both)
        if arm=='full':
            assert all(tree[k][0]=='proof' for k in keys)
        counts({k.split('/')[1]:v for k,v in read('tree')['packets'].items() if k.startswith(arm+'/')})
    for key in ['free','complete']:
        print(key)
        counts(read(key)['packets'])
    raw=read('arbitrary')['tests']
    eyes='eyes/2/c3/1/1/I'
    expected={name+'/'+key for name,rows in raw.items() for key in rows}
    assert len(expected)==70 and eyes in expected
    for name in ['cover','fixed','four','audit']:
        data=read(name)
        assert data['controls']==dict(tiny_no=60,tiny_yes=60,EN=72,FI=72)
        assert set(data['cases'])==expected
        print(name,data['cases'][eyes])
        for kind in ['labels','heads','eyes']:
            cases=[row for key,row in data['cases'].items() if key.startswith(kind)]
            codes=[(c[0],) if name=='audit' else tuple(r[0] for r in c) for c in cases]
            print(kind,Counter(codes))
            assert all(1 not in code for code in codes)
        if name in ['fixed','four']:
            assert all(row[0]==0 and row[3]==0 for row in data['cases'][eyes])
    ex=read('exceptions')
    assert len(ex['cells'])==864
    assert Counter(map(str,ex['cells'].values()))==ex['packets']['eyes']
    print('Disjoint events',min(ex['cells'].values()),median(ex['cells'].values()),max(ex['cells'].values()))
    counts(ex['packets'])
    raw=read("rank_replay")
    for cells,run in [("cells","screen"),("late_cells","late")]:
        assert raw[cells]["first_conflict_confirmed"]==read(run)["packets"]["eyes"]["balanced/no"]
        assert raw[cells]["no_cycle_conflict"]==read(run)["packets"]["eyes"]["balanced/yes"]
    total=[raw["cpu"]+read("replay")["cpu"],0.]
    for key in ['screen','late','free','complete','tree','arbitrary','cover','fixed','four','audit','exceptions']:
        data=read(key)
        cpu=data.get('native',data.get('solver_cpu'))
        if key=='four':
            cpu=cpu[::-1]
        if key=='audit':
            cpu=[cpu,0]
        total=[a+b for a,b in zip(total,cpu)]
        print(key,cpu,data.get('cpu',data.get('driver_cpu')))
    print('Metered',total)
    assert max(total)<1500


if __name__=='__main__':
    main()
