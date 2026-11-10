"""Independent physical replay and compact storage audit; no SAT rerun."""
from tf1281_common import *

def replay():
    clock('replay')
    pins=read(R/'PINS.json')
    for item in pins['pins']:
        assert pin(ROOT/item['path'])=={k:v for k,v in item.items() if k!='commit'}
    for item in read(R/'FREEZE_FI.json')['code']:assert pin(ROOT/item['path'])==item
    prefix=read(G/'inputs/dev_FI_prefix.json');pk=read(G/'inputs/dev_FI_prefix_key.json')
    model.verify(prefix,pk)
    full=read(G/'inputs/dev_FI_completion.json');queries=queried_rows(prefix,pk)
    expected={str(j):{str(r):pk['T'][j][r] for r in rr} for j,rr in queries.items()}
    assert expected==full['witness_rows'] and sum(map(len,expected.values()))==1522
    assert not full.get('fixed_rows') and full['cap']==900 and full['max_texts']==20
    checks=read(R/'STAGE0.json')['result'];assert checks['status']=='PASS'
    assert checks['baseline']['roundtrips']==checks['baseline']['three_row_exact']==10
    assert checks['wrong_row_in_core'] and checks['releasing_only_wrong_row_exact']
    assert checks['automatic_release_exact'] and checks['assumption_tiny_exhaustive_agreement']
    count=0
    for i in range(10):
        p,a=plant('EN' if i%2==0 else 'FI',1278000000000+i,.75)
        j=next(x for x in a['plaintext'][0] if x!=0);a['T'][j]=list(range(83))
        p['ciphertext']=model.physical(a['plaintext'],a['T'],a['q'])
        keys=read(G/'outputs'/f'stage0_controls.json.baseline.control_{i}.certificates.json')['keys']
        assert len(keys)==1
        for key in keys:model.verify(p,key);assert key['plaintext']==a['plaintext'];count+=1
    p,a=plant('FI',1281000000000,.75);j=next(x for x in a['plaintext'][0] if x!=0)
    a['T'][j]=list(range(83));p['ciphertext']=model.physical(a['plaintext'],a['T'],a['q'])
    for tag in ('released','automatic'):
        result=read(G/'outputs'/('stage0_controls.json.'+tag))
        for key in result['keys']:model.verify(p,key);assert key['plaintext']==a['plaintext'];count+=1
    # Independent permutation enumeration, with physical rotate/swap replay.
    n=6;a=2;tk=model.uniform_key(1278006,n,a);pt=[[0,0,1,1,0,1],[0,0,1,0,1]]
    tiny=dict(n=n,a=a,ciphertext=model.physical(pt,tk['T'],tk['q'],n,a),
              crib=[[0,0,None,None,None,None],[0,0,None,None,None]],copies=[[0,2,1,2,1]],
              fixed_q=tk['q'],fixed_actions={'0':list(range(n))})
    legal=0;texts=set()
    for perm in itertools.permutations(range(n)):
        T=[list(range(n)),list(perm)]
        if not model.legal(T,n,a,2):continue
        legal+=1;text=model.decode(tiny['ciphertext'],model.pulls(T,n),tk['q'],n,a)
        if text is None:continue
        try:model.verify(tiny,dict(T=T,q=tk['q'],plaintext=text))
        except AssertionError:continue
        texts.add(json.dumps(text))
    assert legal==66 and len(texts)==1
    for tag in ('baseline.tiny','assumption_tiny'):
        result=read(G/'outputs'/('stage0_controls.json.'+tag))
        assert result['enumeration_exhausted']
        assert {json.dumps(v['plaintext']) for v in result['keys']}==texts
        for key in result['keys']:model.verify(tiny,key);count+=1
    seal=read(R/'SEAL_FI.json')
    for item in seal['files']:assert pin(ROOT/item['path'])==item
    out=read(G/'outputs/dev_FI_completion.json');suffixes=set()
    active={(int(j),int(r)):v for j,rows in expected.items() for r,v in rows.items()}
    for release in out.get('releases',[]):
        core=release['rows'];assert len(core)==release['core_size']
        for row in core:
            pair=(row['letter'],row['row']);assert active.pop(pair)==row['value']
    assert len(active)==out.get('kept_rows',len(active))
    for key in out.get('keys',[]):
        model.verify(full,key)
        assert all(key['T'][j][r]==v for (j,r),v in active.items())
        text=tuple(key['plaintext'][b][t] for b,row in enumerate(full['crib']) for t,v in enumerate(row) if v is None)
        assert text not in suffixes;suffixes.add(text);count+=1
    calls=[json.loads(v) for v in (R/'CALLS.jsonl').read_text().splitlines()]
    for call in calls:
        for name in ('input','output','log'):assert pin(ROOT/call[name]['path'])==call[name]
    events=[json.loads(v) for v in (R/'CHILDREN.jsonl').read_text().splitlines()]
    live=set();maximum=0
    for event in events:
        if event['event']=='launch':assert not live;live.add(event['pid']);maximum=max(maximum,len(live))
        else:assert event['pid'] in live;live.remove(event['pid'])
    assert not live
    clocks=[json.loads(v) for v in (R/'CLOCK.jsonl').read_text().splitlines()]
    minimum=min(v['free_bytes'] for v in clocks if v['stage'].startswith('child_'))
    assert minimum>=6*1024**3
    result=dict(utc=utc(),status='PASS',prefix_characters=766,prefix_ties=360,
                witnessed_rows=1522,independently_replayed_certificates=count,tiny_legal_keys=legal,
                tiny_distinct_texts=len(texts),development_distinct_texts=len(suffixes),
                all_children_reaped=True,children=len(events)//2,max_solver_children=maximum,
                threads_per_solver=1,minimum_free_bytes=minimum,solver_reruns=0,
                scope='Physical certificates independently replayed; UNSAT cores trust pinned SAT encoding, no DRAT proof.')
    dump('REPLAY',result);checkpoint('REPLAY',status='PASS');print('REPLAY PASS',flush=True)

def manifest():
    files=[pin(v) for v in sorted(G.rglob('*')) if v.is_file() and '/tmp/' not in str(v) and '/cache/' not in str(v)]
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,
         regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/tf1281_campaign.py '+v for v in ('setup','controls','fi')]
                      +['/Users/vycdev/eyeloop/venv/bin/python -B scripts/tf1281_finish.py'],
         seeds=dict(baseline_controls=[1278000000000+i for i in range(10)],assumption_control=1281000000000,tiny=1278006),
         versions=read(R/'PINS.json')['versions'],
         dependencies=dict(prefix_input=pin(ROOT/'generated/pf1275/inputs/dev_FI.json'),
                           prefix_certificate=pin(ROOT/'generated/pf1275/outputs/dev_FI.json.prefix.json'),
                           source_manifest=pin(ROOT/'results/tcpartial_1270_20261110/SOURCES.json')),
         storage='All new task/bulk/temp/cache writes task-local. Historical generated inputs read only.'))

if __name__=='__main__':replay();manifest()
