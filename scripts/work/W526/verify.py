"""Cross-check compact receipts and coordinates. Run last from the repo root."""
import json
import screen,replay

def read(name):
    return json.loads((screen.OUT/(name+'.json')).read_text())

def main():
    b=replay.read()
    primary=read('primary')
    assert primary['score']==[0,0] and len(primary['trials'])==36
    for d in primary['trials']:
        k=d['panel']
        p=d['start']
        assert d['heading_ok'] and not d['prefix_ok']
        assert d['first']==([5,9,'merge'] if k in ['E4','W4','E5'] and p==9 else [7,p+1,'split'])
        assert d['stem_clocks']==({'W2':[2],'E3':[6]}.get(k,[]) if p==9 else [])
    for arm in 'NTI':
        assert read('replay')[arm]['hist']=={'(0, 0)':999}
        if arm!='I':
            assert read('replay')[arm]['sha256']==primary[arm]['sha256']
    locations=read('locations')
    assert [sum(locations[k].values()) for k in ('single','single7','cross')]==[34348,46143,717824]
    assert 'hits' not in locations and not any(locations['clause'].values())
    assert sum(v[0]['pairs'] for k,v in read('certificate').items() if k!='seconds')==1464
    power=read('power')
    for mode in screen.MODES:
        for p in (9,25):
            assert power[mode+str(p)]==[[[1,15,1,1,True],[0,0,1000,1000,False]]]*24
        ob=read('obstructions')[mode]
        assert [x.upper() for x in ob['universal'] if len(x)==2]==['NA']
        assert all(not ob[k]['five'] for k in b)
        for k,row in b.items():
            obj=read('middle')[k+mode]
            if obj:
                loc=obj['body']
                assert loc==sorted(set(loc)) and len(loc)==28
                tags=screen.tokens(mode)
                assert len(obj['retain'])==obj['kept']
                ix=[*range(8),*[8+i for i in obj['retain']],*range(21,28)]
                assert screen.conflict([tags[i] for i in ix],[row[loc[i]] for i in ix]) is None
        damage=read('damage')[mode]
        print(mode,'fixed minima',list(map(min,zip(*(r[2:] for r in damage['fixed'])))))
        print(mode,'unrestricted minima',[[min(map(int,h)) for h in damage[arm]] for arm in ('joint','clause')])
    for j in range(2):
        paths=[read('reorder')[k][j] for k in b]
        assert sum(d['pairs'] for d in paths)==6620
        assert all(not d['literal'] and not d['same'] for d in paths)
        print('direction',j,'survivors',sum(len(d['survivors']) for d in paths))
    tagged=[d for k,d in read('retag').items() if k!='seconds']
    assert sum(d['eligible'] for d in tagged)==1456
    assert sum(d['hits'] for d in tagged)==48
    clause=read('clause')
    for arm in 'NTI':
        assert clause[arm]==read('null_replay')[arm]
    for name,d in clause['observed'].items():
        check=read('check_clause')[name]
        assert check==dict(total=d['total'],best=[v for v,p in d['best']])
        for z,(value,loc) in enumerate(d['best']):
            assert len(loc)==28-8 and loc==sorted(set(loc))
            assert screen.conflict(screen.tokens(name[2:])[8:],[b[name[:2]][i] for i in loc]) is None
            delta=[loc[i]-loc[i-1] for i in range(1,len(loc))]
            assert [sum(delta)+1,sum(delta[i]>1 for i in range(19) if i not in (4,10,12)),max(delta)][z]==value
    sizes=[p.stat().st_size for p in screen.OUT.iterdir()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('Checks passed. Files, maximum and total bytes:',len(sizes),max(sizes),sum(sizes))

if __name__=='__main__':
    main()
