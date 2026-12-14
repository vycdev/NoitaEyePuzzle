"""Recount the committed W696 receipts without rerunning the searches."""
from collections import Counter
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[3] / 'results/work/W696'


def get(name):
    return json.loads((OUT/(name+'.json')).read_bytes())


def check_primary():
    main = get('run')
    assert main['banks']['tags']==136 and main['banks']['distinct']==134
    assert main['tiny']['wire_pairs']==8192
    assert sum(v for k,v in main['plants'].items() if k.startswith('plants_'))==1088
    prior = get('../W685/partB')
    caps = [r for r in prior if r['tag'].endswith(('cutall','cuthalf'))
            and r['C2']=='cap' and r['w675']=='open']
    assert len(caps)==129
    selected = {r['idx']:r for r in caps if r['deck']=='D' and r['frame']=='skip'}
    assert len(selected)==62 and sum(x['C2p']=='cap' for x in selected.values())==56
    assert {r['tag'] for r in selected.values()}=={r['tag'] for r in selected.values() if not r['safe']}
    rows = get('eye')
    assert len(rows['settings'])==rows['meta']['unique_settings']==248
    settings = {(i,j) for i in selected for j in range(4)}
    assert {(i,j) for i,j,_ in rows['settings']}==settings
    for side,L in enumerate((24,20)):
        out = rows['stats']['all']['sides'][side]
        reasons = [0]*4
        fail = [0]*L
        tried = 0
        for i,j,(details,counts,checks,capped) in rows['settings']:
            assert not capped and not checks and not any(counts)
            r = selected[i]
            q = details[side]
            n = main['books'][str(r['readers'])]['chars']
            assert q['passed']==0 and sum(q['fail'])==sum(q['why'])==n-L+1
            assert len(q['fail'])==L and q['why'][0]==q['fail'][0]
            assert q['tried']==q['visits']*r['actions']
            assert not q['why'][2] or r['safe']==1
            tried += q['tried']
            reasons = [a+b for a,b in zip(reasons,q['why'])]
            fail = [a+b for a,b in zip(fail,q['fail'])]
        assert (reasons,fail,tried)==(out['why'],out['fail'],out['tried'])
        assert sum(reasons)==out['windows']
    for name in ('controls','conditioned'):
        stats = get(name)
        assert len(stats['reps'])==199 and stats['all']['settings']==199*136*4
        assert all(not any(row[:5]) for row in stats['reps'])
        assert stats['maxima']=={'0':199}
        for q,L in zip(stats['all']['sides'],[24,20]):
            assert q['windows']==199*68*4*sum(b['chars']-L+1 for b in main['books'].values())
            assert sum(q['fail'])==sum(q['why'])==q['windows']
        assert (1+sum(v[0]>=main['tier'] for v in stats['reps']))/200==main['upper_p']==1
    return selected,settings


def check_other(selected,settings):
    prefix = get('prefix')
    rows = prefix['runs']
    assert {(i,j) for i,j,_ in rows}==settings
    assert prefix['split']==2 and all(r['checks']<=2_000_000 for i,j,r in rows)
    assert Counter(str(r['bound']) for i,j,r in rows)==prefix['hist']
    assert sum(min(r['local'])>r['bound'] for i,j,r in rows)==178
    assert sum(r['checks'] for i,j,r in rows)==52099
    assert max(r['checks'] for i,j,r in rows)==3429
    for flag in ('row','any'):
        rows = [(i,j,p) for i,j,m,p in get('relax')['runs'] if m==flag]
        assert {(i,j) for i,j,_ in rows}==settings
        assert [max(sum(bool(c) for c in v[z]) for i,j,v in rows) for z in range(2)]==[11,12]
        assert all(not a[-1] and not b[-1] for i,j,(a,b) in rows)
    spacing = get('spacing')
    assert {(i,j) for i,j,*_ in spacing['rows']}==settings
    assert all(not any(r.values()) and not any(v[1] for v in p) for _,_,p,r in spacing['rows'])
    assert spacing['maxima']==[12,12]
    two = get('edit2')['arms']
    assert {(i,j) for a in two.values() for i,j,*_ in a['runs']}==settings
    for arm in two.values():
        assert arm['peaks']==[16,16] and not arm['caps']
        assert all(not (x[5] or x[9] or x[13]) for x in arm['runs'])
    larger = get('affine')
    for n in (27,30):
        for suffix in ['original','letters']:
            trial = larger[f'{n}_{suffix}']
            d = trial['stats']
            assert sum(trial['preflight'].values())==16
            assert d['nominal']==sum(ns for _,ns,_ in trial['rows'])
            assert d['tested']==sum(ds for _,_,ds in trial['rows'])
            assert all(sum(z.values())==d['tested'] for z in trial['depths'])
            assert not any(d[v] for v in ['caps','pairs','joint','strings0','strings1'])
            assert {i for i,_,_ in trial['rows']}=={i for i,r in selected.items() if r['readers']==n}
            if suffix=='original':
                assert d['primary_checks']==4*len(trial['rows'])
            print(n,suffix,d['tested'],[max(map(int,z)) for z in trial['depths']])
        three = get(f'three{n}')
        ids = {(i,j) for i,j in settings if selected[i]['readers']==n and not selected[i]['safe']}
        actual = {(i,j) for i,j,*_ in three['completed']}
        assert actual<=ids and len(ids)==three['planned']
        if not three['timeout']:
            assert actual==ids
            expected = {(selected[i]['tag'],j) for i,j,*rest in three['completed']
                        if rest[3] or rest[7]} & {(r['tag'],j) for r in selected.values() if r['safe'] for j in range(4)}
            assert {(selected[i]['tag'],j) for i,j,*_ in three['safe_rechecks']}==expected
        print(n,len(actual),'of',len(ids),'certified',len(three['safe_rechecks']),'safe checks')
        for side in [0,1]:
            data = three['completed']
            print(side,'peak',max((x[2+4*side] for x in data),default=0),
                  'hits',sum(x[5+4*side] for x in data))
        assert all(not x[5] and not x[9] and not x[-1] for x in three['completed'])
        gaps = get(f'gaps{n}')
        assert not gaps['timeout'] and not gaps['safe_rechecks']
        assert gaps['toy']['packets']==3750 and gaps['positive']['plants']==16
        assert {(v[0],v[1]) for v in gaps['completed']}==ids
        assert all(not (v[7] or v[11] or v[-1]) for v in gaps['completed'])
        print(n,'gap peaks',[max(v[i] for v in gaps['completed']) for i in (2,3,4,8)])
        sp = get(f'splice{n}')
        assert not sp['timeout'] and {(v[0],v[1]) for v in sp['completed']}==ids
        assert sp['toy']['packets']==3750 and sp['positive']['packets']==24
        assert all(not any(v[3:6]+v[7:9]+[v[14],v[-1]]) for v in sp['completed'])
        hits = {(v[0],v[1]) for v in sp['completed'] if v[9]}
        assert len(hits)==(0 if n==27 else 2)
        assert len(sp['safe_rechecks'])==len(hits)
        assert all(not any(v[3:6]+v[7:10]+[v[-1]]) for v in sp['safe_rechecks'])
        assert {(selected[i]['tag'],j) for i,j in hits}=={
            (selected[x[0]]['tag'],x[1]) for x in sp['safe_rechecks']}
        joint = get(f'joint{n}')
        assert joint['toy']['packets']==2500 and joint['positive']['packets']==8
        assert ('5+3' in joint['arms'])==bool(hits)
        assert '4+4' in joint['arms']
        for tag,arm in joint['arms'].items():
            need = hits if tag=='5+3' else ids
            got = {(v[0],v[1]) for v in arm['completed']}
            assert got<=need and arm['planned']==len(need)
            if not joint['timeout']:
                assert got==need
            assert all(v[5]==v[6]==sum(v[8:]) for v in arm['completed'])
            if tag=='5+3':
                assert all(v[3]==1 and not v[6] for v in arm['completed'])
            print(n,tag,len(got),'of',len(need),'caps',sum(v[7] for v in arm['completed']),
                  'anchor strings',sum(v[3] for v in arm['completed']),
                  'joint pairs',sum(v[6] for v in arm['completed']),
                  'maxes',[max((v[i] for v in arm['completed']),default=0) for i in (2,4)],
                  'seconds',joint['total_s'])
    sizes = [f.stat().st_size for f in OUT.iterdir()]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    print(len(sizes),'receipts',sum(sizes),'bytes, largest',max(sizes))


def rebuild_toys():
    # Build every current C++ variant from scratch after the shared code changes.
    import tempfile
    import edit, gaps, splice, joint
    edit.TMP.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=edit.TMP) as work:
        for name,hi in [('edit',2),('three',3)]:
            program = edit.build(work,name)
            rows = [edit.toy(program,k) for k in range(hi+1)]
            old = get('edit2' if name=='edit' else 'three30')['toys']
            assert all(x['pairs']==y['pairs'] and x['packets']==y['packets']
                       for x,y in zip(rows,old))
            print(name,sum(x['packets'] for x in rows),'toy packets')
        for mod in (gaps,splice,joint):
            name = mod.__name__
            result = (mod.tiny if name=='gaps' else mod.toy)(edit.build(work,name))
            old = get(name+'30')['toy']
            assert all(result[k]==old[k] for k in old if k!='seconds')
            print(name,result['packets'],'toy packets')


if __name__ == '__main__':
    import sys
    if '--native' in sys.argv:
        rebuild_toys()
    else:
        check_other(*check_primary())
