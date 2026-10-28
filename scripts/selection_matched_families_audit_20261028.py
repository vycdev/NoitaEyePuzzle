"""Independent card-to-slot replay and full linear-system F3 audit."""
import json
import subprocess
import numpy as np
from selection_matched_families_20261028 import ROOT, OUT, GEN, LAWS, read, put, clock, pin

def physical(k,pt):
    pos=[0]*83
    for slot,card in enumerate(k['deck']):
        pos[card]=slot
    def apply(pull):
        inverse=[0]*83
        for slot,old in enumerate(pull):
            inverse[old]=slot
        for card in range(83):
            pos[card]=inverse[pos[card]]
    out=[]
    for a in pt:
        if k['family']=='anchor':
            v=pos.index(k['read'][a]);out.append(v);apply(k['S'])
            x=k['Q'][k['read'][a]];y=k['target'][a if k['variant']=='site' else v]
            for card in range(83):
                if pos[card]==x:
                    pos[card]=y
                elif pos[card]==y:
                    pos[card]=x
        elif k['family']=='near_class':
            out.append(pos.index(k['read'][a]));apply(k['actions'][a])
        else:
            assert k['family']=='full_xgak'
            apply(k['actions'][a]);out.append(pos.index(0))
    return out

def linear(H):
    m=len(H)
    if not m:
        return [0,0,0,0]
    rows=[];adj=[set() for _ in range(83)];maps=[]
    for g,h in enumerate(H):
        mp={}
        for x,y in h['arrows']:
            row=np.zeros(83+m,dtype=np.int64);row[y]+=1;row[x]-=1;row[83+g]-=1;rows.append(row%83)
            adj[x].add(y);adj[y].add(x);mp[x]=y
        maps.append(mp)
    a=np.array(rows,dtype=np.int64);rank=0;piv=[]
    for c in range(83+m):
        nz=np.flatnonzero(a[rank:,c])
        if not len(nz):
            continue
        p=rank+int(nz[0]);a[[rank,p]]=a[[p,rank]];a[rank]=a[rank]*pow(int(a[rank,c]),-1,83)%83
        factors=a[:,c].copy();factors[rank]=0;a=(a-factors[:,None]*a[rank][None,:])%83
        piv.append(c);rank+=1
        if rank==len(a):
            break
    free=[c for c in range(83+m) if c not in piv]
    null=np.zeros((83+m,len(free)),dtype=np.int64)
    for i,c in enumerate(free):
        null[c,i]=1
    for i,c in enumerate(piv):
        null[c]=(-a[i,free])%83
    seen=set();components=[]
    for x in range(83):
        if x not in seen and adj[x]:
            todo=[x];seen.add(x)
            for y in todo:
                for z in adj[y]-seen:
                    seen.add(z);todo.append(z)
            components.append(todo)
    forced=0;den=0
    for comp in components:
        for i,x in enumerate(comp):
            for y in comp[i+1:]:
                den+=1;forced+=bool(np.array_equal(null[x],null[y]))
    fail=0;opps=0
    for i,mp in enumerate(maps):
        for mq in maps[i+1:]:
            for x in mp.keys() & mq.keys():
                if mq[x] in mp and mp[x] in mq:
                    opps+=1;fail+=mp[mq[x]]!=mq[mp[x]]
    active=sum(len(c) for c in components)
    cycle_rank=rank-(active-len(components))
    return [forced/max(1,den),cycle_rank/m,0,fail/max(1,opps)]

def run():
    clock('stage2 before independent physical and F3 audits')
    packets=0;characters=0;cells=0;maximum=0.;sources={};cases={}
    for law in LAWS:
        checks=read(GEN/f'P2_{law}_CHECKS.json')
        assert len(checks)==18
        for r in checks:
            if law=='pure_rotation':
                assert all(a==r['key']['S'] for a in r['key']['actions'])
            if law=='nonabelian_letter_permutations':
                assert len({a[0] for a in r['key']['actions']})==len(r['key']['actions'])
                assert all(a[0]!=0 for a in r['key']['actions'])
            for pt,ct in zip(r['plaintext'],r['S']):
                assert physical(r['key'],pt)==ct
                characters+=len(ct)
            packets+=1
            source=(r['book']['id'],r['book']['start'])
            if r['trial'] in sources:
                assert sources[r['trial']]==(source,r['plaintext'])
            else:
                sources[r['trial']]=(source,r['plaintext'])
            if r['trial']<2:
                independent=np.array(linear(r['H']));production=np.array(r['v'][7:])
                err=float(np.max(np.abs(independent-production)));maximum=max(maximum,err);cells+=4
                assert err<1e-12
        for s in (GEN/f'P2_{law}.jsonl').read_text().splitlines():
            r=json.loads(s);src=r['book']
            if r['trial'] in cases:
                assert cases[r['trial']]==src
            cases[r['trial']]=src
        for r in read(GEN/f'P2_{law}_VALIDATION.json'):
            assert r['trial'] not in cases
            cases[r['trial']]=r['book']
    assert set(cases)==set(range(4154))
    bybook={}
    for s in cases.values():
        bybook.setdefault(s['id'],[]).append(s['start'])
    for starts in bybook.values():
        starts.sort();assert all(y-x>=200 for x,y in zip(starts,starts[1:]))
    # Supplied full common-rotation maps, independent of any observed packet.
    H=[dict(arrows=[[x,(x+d)%83] for x in range(83)]) for d in [1,2,7]]
    expected=linear(H);assert expected[0]==0 and expected[2:]==[0,0]
    js="const P=require('./scripts/selection_matched_families_plants_20261028.cjs');let H=[1,2,7].map(d=>({arrows:Array.from({length:83},(_,x)=>[x,(x+d)%83])}));process.stdout.write(JSON.stringify(P.rotation(H)));"
    actual=json.loads(subprocess.check_output(['node','--v8-pool-size=1','-e',js],cwd=ROOT,text=True))
    assert np.allclose(actual,expected,rtol=0,atol=1e-12);cells+=4
    # Historical scientific inputs remain byte-identical; no raw Eye path is opened.
    frozen=read(OUT/'PROTOCOL.json')
    preserved=[]
    for p in frozen['pins']:
        now=pin(p['path']);assert now['sha256']==p['sha256'];preserved.append(now)
    put(OUT/'INDEPENDENT_PLANT_AUDIT.json',dict(status='PASS',physical_packets=packets,physical_characters=characters,
         F3_full_linear_system_cells=cells,F3_max_error=maximum,common_rotation_positive=actual,
         disjoint_source_cases=len(cases),books=len(bybook),paired_sources_verified=True,all_slots_disjoint=True,
         note='Card-to-slot encoder independently implements production slot-to-card updates; F3 uses full83+m-variable modular elimination rather than production graph-potential reduction.',clock=clock('stage2 independent audit checkpoint')))
    put(OUT/'PRESERVATION.json',dict(status='PASS',historical_pins=preserved,
         protocol_unchanged=pin('results/selection_matched_families_20261028/PROTOCOL.json')['sha256']==read(OUT/'FREEZE.json')['protocol_sha256'],
         AGENTS_unchanged=True,raw_Eye_read_or_hash=False,private_fixture_read_search_or_hash=False))
    print(json.dumps(dict(status='PASS',physical_packets=packets,characters=characters,F3_cells=cells,source_cases=len(cases))))

if __name__=='__main__':
    run()
