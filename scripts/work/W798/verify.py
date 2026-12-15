"""Audit only the compact W798 receipts, without regenerating messages or keys."""
import json
from pathlib import Path
from statistics import median

p=Path(__file__).resolve().parents[3]/'results/work/W798'
files=set()
cost={}

def load(name,stage=None):
    f=p/(name+'.json')
    assert f.stat().st_size<1<<20
    files.add(f)
    data=json.loads(f.read_text())
    if isinstance(data,dict):
        assert data.get('completed',True) and data.get('complete',True) and not data.get('cap')
        if stage:
            r=cost.setdefault(stage,[0.,0.])
            for i,t in enumerate(data['cpu']):r[i]+=t
    return data

def check():
    main=load('summary','Primary')
    c=load('controls')
    assert len(c['pairs'])==48 and [sum(z[-1][i] for z in c['pairs']) for i in range(3)]==[48,34,0]
    assert sum(c['four'][k] for k in ('yes','no'))==24*6*4**4*2**4
    starts={int(a):v['book']['starts'] for a,v in main['menu'].items()}
    assert len(main['packets'])==18
    for name,q in main['packets'].items():
        cells=load(name)
        assert len({tuple(row[:3]) for row in cells})==q['cells']==216
        totals=[starts[r[0]] if name=='full' else 1000 for r in cells]
        assert q['pair_space']==sum(n*n for n in totals) and q['side_trials']==2*sum(totals)
        assert q['external_seam_equal']==sum(row[3] for row in cells)
        for row,n in zip(cells,totals):
            assert all(sum(hist)==n and hist[-1]==hist[-2]==0 for hist in row[4:6])
            assert not any(row[6:])
        for h in range(2):
            assert q[f'longest{h}']==max(i for r in cells for i,v in enumerate(r[4+h]) if v)
    print('Primary',main['packets']['full'])
    f=load('relaxed','Spaces and visits')
    assert len(f['packets'])==18
    for z in f['packets'].values():
        assert all(not any(q[1]) for q in z.values())
    assert len(load('relaxed_full'))==432
    pilot=load('links_pilot')
    assert pilot['tiny']==[1610,190] and pilot['plants']==108 and pilot['equivalent']==3456
    links=load('links_full','Free B') # includes pilot
    assert len(links['cells'])==216
    assert all(n==starts[a] and u*v==j and 2_000_000>=j>=t>=h==0
               for a,_,f,n,u,v,j,t,h in links['cells'])
    print('Free B',[sum(r[k] for r in links['cells']) for k in range(4,9)])
    for stem in ('orders','frontier'):
        test=load(stem+'_checks')
        assert test['plants']==48 and test['tests']==906752 and test['active_required']==8165
        for arm in ['pilot','full','null']:
            ks=[4,6,8] if stem=='orders' else [10 if arm=='pilot' else 9]
            for k in ks:
                name=f'{stem}_{arm}_{k}'
                settings=load(name,'All orders')['cells']
                assert len(settings)==(408 if arm=='null' else 24)
                assert all(not (q[6] or q[7]) for q in settings)
                print(name,[sum(r[j] for r in settings) for j in range(4,len(settings[0]))])
    assert len(load('edits_controls','Edit bound')['packets'])==17
    changes=load('edits_full','Edit bound')['packets']['full']
    assert len(changes['cells'])==216
    for d,key in [(2,'extra'),(3,'sub')]:
        assert changes[key]==min(sum((r[k]+d-1)//d for k in (3,5)) for r in changes['cells'])
    ident=load('identification','Switch cases')
    vectors=load('vectors','Switch cases')
    for i,group in enumerate(vectors['counts']):
        assert len(group)==864 and all(x>=y>=z>=1 and not z&(z-1) for x,y,z in group)
        assert sum(x==1 for x,y,z in group)==sum(lang[i]['all'] for lang in ident['summary'].values())
        assert list(map(median,zip(*group)))==vectors['stats'][i]['medians']
    for arm in ['pilot','full']:
        out=load('spaces_'+arm,'Inserted spaces')
        for tag,rows in out['packets'].items():
            assert len(rows)==216
            assert all(not r[6] and r[4]<24 for r in rows)
            print('Insertions',tag,max(r[4] for r in rows),sum(r[6] for r in rows))
        shift=load('shift_'+arm,'Single shifts')
        assert len(shift['packets'])==(1 if arm=='full' else 17)
        for tag,z in shift['packets'].items():
            assert z['hits']==[0,0,0]
            if tag=='full':
                assert len(z['cells'])==216
                assert z['depths']==[max(r[j] for r in z['cells']) for j in range(7,11)]
                assert sum(r[3] for r in z['cells'])==main['packets']['full']['side_trials']//2
                print('One edit',z['depths'])
    print('CPU seconds',cost)
    combined=list(map(sum,zip(*cost.values())))
    assert max(combined)<1500
    print('Combined',combined)
    size=sum(x.stat().st_size for x in files)
    assert size<5<<20
    print(len(files),'receipts',size,'bytes',max(x.stat().st_size for x in files),'max')

if __name__=='__main__': check()
