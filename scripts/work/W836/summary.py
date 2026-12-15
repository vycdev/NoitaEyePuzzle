"""Cross-check cap accounting and combine the five follow-ups with the main table."""
from collections import Counter
import hashlib
from common import OUT, ROUTES, HERE, read, save, clock
from exact import TARGETS


def combine(group):
    grids=[read(group+'_'+route) for route in ROUTES]
    base=[read('suffix_'+group+str(j)) for j in (0,1)]
    seq=read('ladder_'+group)
    exact=read('exact_'+group)
    f=read('forced')
    spent=[0.,0.]
    spent_exact=[0.,0.]
    high=[0,0]
    primary=Counter()
    relaxed=Counter()
    follow=Counter()
    last=Counter()
    rows={}
    assert len(seq['results'])==len(grids[0]['records'])
    for i,(a,b) in enumerate(zip(*(g['records'] for g in grids))):
        tag=a['tag']
        assert b['tag']==tag and a['sha']==b['sha']
        assert a['status']==b['status'] or 'CAP' in (a['status'],b['status'])
        primary[a['status']+'_'+b['status']]+=1
        used=[r['records'][i]['branches'] for r in base]
        assert all(g['records'][i]['tag']==tag and g['records'][i]['status']=='NO' for g in base)
        steps=seq['results'][tag]
        assert 1<=len(steps)<=9
        for k,pair in enumerate(steps,8):
            assert k==7+len(steps) or all(r['status']=='NO' for r in pair)
            assert all(r['status']!='YES' or r['physical'] for r in pair)
            assert set(r['status'] for r in pair)!={'YES','NO'}
            for j,r in enumerate(pair):
                used[j]+=r['branches']
                spent[j]+=r['sec']
        state='_'.join(r['status'] for r in pair)
        relaxed[state]+=1
        last[k-int(state!='NO_NO')]+=1
        key=tag.partition('_')[2]
        if group=='eyes':
            rows[tag]=[a['status'],a['branches'],b['status'],b['branches'],k]
            assert state=='YES_YES'
            assert (key in TARGETS)==('CAP' in (a['status'],b['status']))
        if key in TARGETS:
            pair=exact['results'][tag]
            follow['_'.join(r['status'] for r in pair)]+=1
            if all(r['status']=='NO' for r in pair):
                assert pair[0]['sha']==pair[1]['sha'] and pair[0]['tested']==pair[1]['tested']
            for j,r in enumerate(pair):
                assert r['prior']==used[j] and r['k']==TARGETS[key]
                used[j]+=r['inner']+r['outer']
                spent_exact[j]+=r['sec']
            if group=='eyes':
                proof=f['details'][tag]
                assert proof['counts']=={'both':pair[0]['tested']}
                assert proof['replay']['sha']==pair[0]['sha'] and proof['replay']['prior']==used[0]
                used[0]+=proof['replay']['outer']+proof['replay']['inner']
                assert pair[0]['k']==k and all(r['status']=='NO' and r['inner']==0 for r in pair)
        for j in range(2):
            high[j]=max(high[j],used[j])
        assert max(used)<=5000000 and max(a['branches'],b['branches'])<=5000000
    assert sum(follow.values())==len(exact['results'])
    assert all(abs(spent[j]-seq['cpu'][j])<1e-5 and abs(spent_exact[j]-exact['cpu'][j])<1e-5
               for j in range(2))
    cpu=[grids[j]['cpu']+base[j]['cpu']+spent[j]+spent_exact[j] for j in range(2)]
    if group=='eyes':
        cpu[0]+=f['cpu']
    assert max(cpu)<(1800 if group=='eyes' else 600)
    return dict(main=primary,steps=relaxed,confirmed_front=last,exact=follow,
                table=rows,peak_suffix_branches=high,native_decisions=cpu)


def main():
    report={k:combine(k) for k in ['null','eyes']}
    for rt in ROUTES:
        late=Counter((r['tag'].split('_')[-1],r['status']) for r in read('late')[rt])
        assert all(late[(k,'YES' if k!='together' else 'NO')]==24 for k in ['left','right','together','legal'])
    assert sum(v['counts']['both'] for v in read('forced')['details'].values())==242
    assert sum(v['tuples'] for v in read('recount').values())==108004181
    print(report)
    report['end']=clock()
    report['sources']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in HERE.iterdir()
                       if f.suffix in ['.py','.cpp']}
    save('summary',report)
    sizes=[p.stat().st_size for p in OUT.glob('*.json')]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))


if __name__=='__main__':
    main()
