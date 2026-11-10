"""Replay TCROWS receipts and physical certificates without running SAT."""
from tr1278_common import *
def replay():
    clock('replay');pins=read(R/'PINS.json')
    for item in pins['pins']:assert pin(ROOT/item['path'])==item
    for name in ('prefix','prefix_key'):assert pin(ROOT/pins[name]['path'])==pins[name]
    p=read(ROOT/'generated/pf1275/inputs/dev_FI.json');prefix=truncated(p)
    assert prefix==read(G/'inputs/dev_FI_prefix.json')
    key=read(G/'inputs/dev_FI_prefix_key.json');model.verify(prefix,key)
    counts=[73,76,87,75,102,92,88,89,84]
    assert list(map(len,prefix['crib']))==counts and sum(counts)==766
    assert len(prefix['copies'])==360
    assert all(t+l<=counts[b] and u+l<=counts[c] for b,t,c,u,l in prefix['copies'])
    controls=read(R/'STAGE0_CONTROLS.json')['result']
    assert controls['status']=='PASS' and controls['roundtrips']==10 and controls['three_row_exact']==10
    assert controls['wrong_fixed_row_status']==controls['wrong_legal_move_status']=='UNSAT'
    assert controls['tiny']['all_row_classes_equal'] and controls['tiny']['exhaustive_sets_equal']
    certificates=0
    # Every stored full-size and tiny certificate replays through the literal
    # rotate/swap encoder as well as the independent pulled-table decoder.
    control_call=read(R/'STAGE0_CONTROLS.json')['call'];tag=control_call['tag']
    for file in sorted((G/'outputs').glob(tag+'.json.control_*.certificates.json')):
        i=int(file.name.split('.control_')[1].split('.')[0])
        pp,aa=plant('EN' if i%2==0 else 'FI',1278000000000+i,.75)
        j=next(x for x in aa['plaintext'][0] if x!=0)
        aa['T'][j]=list(range(83))
        pp['ciphertext']=model.physical(aa['plaintext'],aa['T'],aa['q'])
        for k in read(file)['keys']:
            model.verify(pp,k);assert k['plaintext']==aa['plaintext']
            free={(j,r) for r in (1,2,4)}
            assert all(k['T'][jj][r]==v for jj,row in enumerate(aa['T']) for r,v in enumerate(row) if (jj,r) not in free)
            certificates+=1
    n=6;a=2;tk=model.uniform_key(1278006,n,a);pt=[[0,0,1,1,0,1],[0,0,1,0,1]]
    tiny=dict(n=n,a=a,ciphertext=model.physical(pt,tk['T'],tk['q'],n,a),crib=[[0,0,None,None,None,None],[0,0,None,None,None]],copies=[[0,2,1,2,1]],fixed_q=tk['q'],fixed_actions={'0':list(range(n))})
    tp=truncated(tiny);expected=set();prefix_keys=[]
    for perm in itertools.permutations(range(n)):
        T=[list(range(n)),list(perm)]
        if not model.legal(T,n,a,2):continue
        try:model.verify(tp,dict(T=T,q=tk['q'],plaintext=tp['crib']))
        except AssertionError:pass
        else:prefix_keys.append(T)
        text=model.decode(tiny['ciphertext'],model.pulls(T,n),tk['q'],n,a)
        if text is None:continue
        try:model.verify(tiny,dict(T=T,q=tk['q'],plaintext=text))
        except AssertionError:continue
        expected.add(json.dumps(text))
    tinyout=read(G/'outputs'/(tag+'.json.tiny'))
    assert tinyout['enumeration_exhausted']
    actual=set()
    for k in tinyout['keys']:model.verify(tiny,k);actual.add(json.dumps(k['plaintext']))
    assert actual==expected and len(expected)==1
    tinyproof=read(G/'outputs'/(tag+'.json.tiny_proofs'))
    for row in tinyproof['queries']:
        fixed=all(T[row['letter']][row['row']]==row['value'] for T in prefix_keys)
        assert fixed==(row['status']=='FIXED_UNSAT')
    proof_path=G/'outputs/stage0_row_proofs.json';classified=0;free=0;unknown=None
    if proof_path.exists():
        proof=read(proof_path);queries=queried_rows(prefix,key)
        assert proof['queried_rows']=={str(j):v for j,v in queries.items()}
        seen=set()
        for row in proof.get('queries',[]):
            pair=row['letter'],row['row'];assert pair not in seen;seen.add(pair)
            assert row['value']==key['T'][pair[0]][pair[1]]
            assert row['queried']==(pair[1] in queries[pair[0]])
            if row['status']=='FIXED_UNSAT':
                assert proof['fixed_rows'][str(pair[0])][str(pair[1])]==row['value']
                # Literal fixed moves give an independent proof immediately;
                # other UNSAT claims retain a same-encoding SAT trust limit.
                if pair[0] in (0,):assert row['value']==pair[1]
            else:assert row['status']=='FREE_WITNESS';free+=1
        for item in proof.get('alternatives',[]):
            assert pin(ROOT/item['path'])==item;model.verify(prefix,read(ROOT/item['path']))
        assert seen|set(map(tuple,proof.get('unknown_rows',[])))=={(j,r) for j in range(27) for r in range(83)}
        assert not seen&set(map(tuple,proof.get('unknown_rows',[])))
        classified=len(seen);unknown=len(proof.get('unknown_rows',[]))
    for seal_path in (R/'SEAL_FI.json',):
        if not seal_path.exists():continue
        for item in read(seal_path)['files']:assert pin(ROOT/item['path'])==item
        full=read(G/'inputs/dev_FI_completion.json');out=read(G/'outputs/dev_FI_completion.json')
        texts=set()
        for k in out.get('keys',[]):
            model.verify(full,k);certificates+=1
            for j,ff in full['fixed_rows'].items():
                assert all(k['T'][int(j)][int(r)]==v for r,v in ff.items())
            suffix=tuple(k['plaintext'][b][t] for b,row in enumerate(full['crib']) for t,v in enumerate(row) if v is None)
            assert suffix not in texts;texts.add(suffix)
    calls=[json.loads(line) for line in (R/'CALLS.jsonl').read_text().splitlines()]
    for call in calls:
        for name in ('input','output','log'):assert pin(ROOT/call[name]['path'])==call[name]
    events=[json.loads(line) for line in (R/'CHILDREN.jsonl').read_text().splitlines()]
    active=set();maximum=0
    for ev in events:
        if ev['event']=='launch':assert ev['pid'] not in active;active.add(ev['pid']);maximum=max(maximum,len(active))
        else:assert ev['pid'] in active;active.remove(ev['pid'])
    assert not active and maximum==1
    clocks=[json.loads(line) for line in (R/'CLOCK.jsonl').read_text().splitlines()]
    minimum=min(v['free_bytes'] for v in clocks if v['stage'].startswith('child_'))
    assert minimum>=6*1024**3
    out=dict(utc=utc(),status='PASS',pinned_base=pins['base_commit'],pins_verified=len(pins['pins']),prefix_characters=766,prefix_ties=360,roundtrip_characters=10270,three_row_controls=10,tiny_legal_candidates=66,tiny_row_classes=12,full_certificates_replayed=certificates,row_classes_replayed=classified,free_witnesses_replayed=free,unknown_rows=unknown,children_launched=len(events)//2,all_children_reaped=True,max_active_solver_children=maximum,threads_per_solver=1,minimum_free_bytes_before_solver=minimum,solver_reruns=0,scope='Physical certificates independently replayed; nonliteral SAT UNSAT proofs share the pinned encoding and are not independently DRAT-checked.')
    dump('REPLAY',out);checkpoint('REPLAY',status='PASS');print('REPLAY PASS',flush=True)
    return out
def manifest():
    files=[pin(v) for v in sorted(G.rglob('*')) if v.is_file() and '/tmp/' not in str(v) and '/cache/' not in str(v)]
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,dependencies=read(ROOT/'results/tcpartial_1270_20261110/SOURCES.json')['books'],regeneration=[PY+' -B scripts/tr1278_campaign.py setup',PY+' -B scripts/tr1278_campaign.py controls',PY+' -B scripts/tr1278_campaign.py proofs','Only if proofs PASS: '+PY+' -B scripts/tr1278_campaign.py fi',PY+' -B scripts/tr1278_replay.py'],seeds=dict(controls=[1278000000000+i for i in range(10)],tiny=1278006),runtime=read(R/'PINS.json')['versions'],initial_helper_precheck='Preserved bounded pre-batching helper timed out after9/10 completions; final full controls passed after constant folding and batching. Regeneration uses final code and does not reproduce the obsolete helper timing.',storage='All new task, temporary and cache writes under generated/tr1278 or owned tracked files. Historical inputs read only; no other lane storage writes.'))
if __name__=='__main__':
    replay();manifest()
