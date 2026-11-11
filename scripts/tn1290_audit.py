"""Input-only pilot regeneration, independent key replay and child audit."""
from tn1290_common import *
def main():
    offline='--read-only'in sys.argv
    if offline:
        # Later input-only audits must not alter committed historical receipts
        # or charge the historical task clock as a new timed experiment.
        import tn1290_common
        tn1290_common.event=lambda *args,**kw:None
    else:clock('audit',True)
    for row in read(R/'GEOMETRY_PINS.json')['files']:assert pin(ROOT/row['path'])==row
    model=base();regenerated=[]
    for c in read(R/'INPUTS.json')['cases']:
        p,a=plant(model,c['language'],c['seed']);raw=(json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
        assert sha(raw)==c['input']['sha256'];regenerated.append(c['language'])
    calls=[json.loads(v)for v in(R/'CALLS.jsonl').read_text().splitlines()]
    replayed=[]
    for c in calls:
        for field in ('input','output','log'):assert pin(ROOT/c[field]['path'])==c[field]
        p=read(ROOT/c['input']['path']);out=read(ROOT/c['output']['path'])
        assert not out['keys']or c['seconds']<=p['cap'],'LATE_KEY_CANNOT_BE_CREDITED'
        for k in out['keys']:
            model.verify(p,k);independent(p,k);replayed.append(dict(tag=c['tag'],characters=sum(map(len,k['plaintext'])),messages=len(k['plaintext'])))
        late=Path(str(ROOT/c['output']['path'])+'.late_uncredited')
        if late.exists():
            for k in read(late).get('keys',[]):
                model.verify(p,k);independent(p,k);replayed.append(dict(tag=c['tag']+'_late_uncredited',characters=sum(map(len,k['plaintext'])),messages=len(k['plaintext']),credited=False))
    # Finite checks run directly rather than as long solver children. Restore
    # their input packets from the declared seeds and audit those keys too.
    for unknown,specs in ((False,((4,2,2),(5,2,8),(6,2,18))),(True,((4,2,2),(5,2,7),(6,2,12)))):
        for i,(n,a,length)in enumerate(specs):
            seed=(1290000004000 if unknown else 1290000003000)+i
            key=model.uniform_key(seed+100,n,a);rng=random.Random(seed)
            text=[[rng.randrange(a)for _ in range(length)]for _ in range(2)]
            p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_actions={'0':key['T'][0]},copies=[])
            if unknown and i==1:p['fixed_names']={'0':key['q'][0]}
            if not unknown:p['fixed_q']=key['q']
            tag=f'names_finite{n}'if unknown else f'finite_False_{n}'
            op=G/'outputs'/(tag+'.json')
            if not op.exists():continue
            for k in read(op)['keys']:
                model.verify(p,k);independent(p,k);replayed.append(dict(tag=tag,characters=sum(map(len,k['plaintext'])),messages=len(k['plaintext'])))
    events=[json.loads(v)for v in(R/'CHILDREN.jsonl').read_text().splitlines()]
    launches=[v for v in events if v['event']=='launch'];reaps=[v for v in events if v['event']in('reap','emergency_reap')]
    assert collections.Counter(v['pid']for v in launches)==collections.Counter(v['pid']for v in reaps),'UNREAPED_OWN_CHILD'
    assert all(v['free_bytes']>=6*1024**3 for v in launches)
    active=set();high=0
    for v in events:
        if v['event']=='launch':active.add(v['pid']);high=max(high,len(active))
        else:active.remove(v['pid'])
    assert high<=2 and not active
    receipt=dict(status='PASS',utc=utc(),pilot_inputs_regenerated=regenerated,retained_answers_read=False,key_receipts=replayed,key_receipt_count=len(replayed),characters=sum(v['characters']for v in replayed),children_launched=len(launches),children_reaped=len(reaps),max_numerical_children=high,all_launches_above_6_gib=True)
    if offline:
        print(json.dumps(receipt,sort_keys=True));return
    dump('AUDIT',receipt)
    files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore']
    import importlib.metadata
    commands=[PY+' -B scripts/tn1290_setup.py',PY+' -B scripts/tn1290_run.py stage0',PY+' -B scripts/tn1290_checks.py',PY+' -B scripts/tn1290_run.py stage1',PY+' -B scripts/tn1290_names.py checks',PY+' -B scripts/tn1290_run.py stage2']
    if(R/'EXACT_ONLY_83.json').exists():commands.append(PY+' -B scripts/tn1290_diagnose.py')
    commands.append(PY+' -B scripts/tn1290_audit.py --read-only')
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,bytes=sum(v['bytes']for v in files),dependencies=dict(python=sys.version,numpy=importlib.metadata.version('numpy'),python_sat=importlib.metadata.version('python-sat'),sat='cadical195'),commands=commands,seeds=[1266000030000,1266000030001,*range(1290000001000,1290000001003),1290000002000,1290000002001,*range(1290000003000,1290000003003),*range(1290000003100,1290000003103),*range(1290000004000,1290000004003),*range(1290000004100,1290000004103),1290000005000,1290000005001,1290000005062,1290000005063],owned_source=[pin(p)for p in sorted((ROOT/'scripts').glob('tn1290_*.py'))],reproduction='Immutable sources restored with git show; public body copies strictly hash checked. A newly authorized timed refit requires new task storage and a new start anchor, never replacement of retained receipts; timing may vary. The --read-only audit is repeatable after this task clock expires, without changing historical receipts. It reads input/output packets, never retained historical answer files.'))
    print('AUDIT PASS',len(replayed),'keys;',len(reaps),'children reaped',flush=True)
if __name__=='__main__':main()
