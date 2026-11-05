"""Exactly one counts-only Eye trial per retained finite key prior."""
from m79_1044_io import *
from fractions import Fraction
clock('stage3_nulls_before')
plan=read(R/'EYE_PLAN1044.json');assert plan['status']=='FROZEN'
for key in ['frozen_model','frozen_counter','frozen_physical','frozen_table','frozen_null']:
    assert sha(plan[key]['path'])==plan[key]['sha256'],('PIN_CHANGED',key)
for model in plan['passing']:
    path=R/f'EYE_PROTOCOL_{model}1044.json'
    head=subprocess.check_output(['git','log','-1','--format=%H','--',str(path)],text=True).strip()
    assert head;subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main'],check=True)
assert not (R/'EYE_STARTED1044.json').exists(),'Single Eye access already consumed'
write(R/'EYE_STARTED1044.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),source=plan['eye_source'],protocols_pushed=True,read_budget=1))
source=Path(plan['eye_source']);raw=source.read_bytes()
if source.name=='messages.json':
    assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    records=json.loads(raw)['messages']
    if not isinstance(records,dict):records={next(str(z[k]) for k in ['name','id','key'] if k in z):z for z in records}
    parent=[records[name]['values'][1:] for name in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
    framed=(json.dumps(dict(ciphertext=parent),indent=2,sort_keys=True)+'\n').encode()
else:
    framed=raw;parent=json.loads(raw)['ciphertext']
assert hashlib.sha256(framed).hexdigest()=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
(G/'EYE_PARENT1044.json').write_bytes(framed)
validate_framing(parent);assert set(sum(parent,[]))==set(range(83))
assert all(x!=y for b in parent for x,y in zip(b,b[1:]))
hits=independent_blocks(parent)
assert sorted(native_blocks(parent),key=lambda h:(h['i'],h['j'],h['s'],h['u'],h['t']))==hits
assert len(hits)==18
certs=[];nullrecords=[];null_outputs={};entry_nulls={}
for mi,model in enumerate(plan['passing']):
    clock('stage3_candidate_nulls_before',candidate=model)
    packets=[];own=[e for e in plan['entries'] if e['candidate']==model]
    for entry in own:
        cfg=configurations(model)[entry['config']];assert digest(cfg['q'])==entry['q_sha256']
        for i,seed in enumerate(entry['null_seeds']):
            null,cert=null_packet(parent,seed,hits);path=G/f'inputs/eye_null_{entry["j"]}_{i}.json';write(path,dict(ciphertext=null))
            cert.update(j=entry['j'],candidate=model,replicate=i,input=pin(path));certs.append(cert)
            entry_nulls[(entry['j'],i)]=path;packets.append(packet(null,cfg['q']))
    out,rec=batch('eye_nulls_'+model,packets);null_outputs[model]=out;nullrecords.append(rec)
    rows=[]
    for k,e in enumerate(own):
        rows.append(dict(j=e['j'],config=e['config'],survivor_ids=[out[4*k+i]['survivor_ids'] for i in range(4)]))
    write(R/f'EYE_NULL_COUNTS_{model}1044.json',dict(status='SEALED_BEFORE_EYE_COUNTS',candidate=model,entries=4*len(own),surviving_entries=sum(bool(z['survivor_ids']) for z in out),surviving_keys=sum(len(z['survivor_ids']) for z in out),rows=rows,counter=rec))
    clock('stage3_candidate_nulls_complete',candidate=model,null_entries=len(packets),survivors=sum(bool(z['survivor_ids']) for z in out))
fullcert=G/'EYE_NULL_CERTIFICATES1044.json';write(fullcert,certs)
write(R/'EYE_NULL_SEAL1044.json',dict(status='ALL_NULL_COUNTS_SEALED_BEFORE_ANY_EYE_COUNT',utc=dt.datetime.now(dt.timezone.utc).isoformat(),certificates=pin(fullcert),null_count=len(certs),redraws=0,parent=pin(G/'EYE_PARENT1044.json'),detected_blocks=18,all36forks_preserved=True,all_certificates_pass=all(c['label']=='NULL_CERTIFIED' for c in certs),counts=[pin(R/f'EYE_NULL_COUNTS_{m}1044.json') for m in plan['passing']],counters=nullrecords))
checkpoint('stage3 seal all matched null counts before Eye counting')
clock('stage3_eyes_before')
summaries=[];checks=[]
for mi,model in enumerate(plan['passing']):
    own=[e for e in plan['entries'] if e['candidate']==model]
    eout,erec=batch('eyes_'+model,[packet(parent,configurations(model)[e['config']]['q']) for e in own]);nout=null_outputs[model]
    rows=[];b=c=ties=0
    for k,e in enumerate(own):
        live=bool(eout[k]['survivor_ids']);nlive=bool(nout[4*k]['survivor_ids'])
        b+=live and not nlive;c+=nlive and not live;ties+=live==nlive
        rows.append(dict(j=e['j'],config=e['config'],survivor_ids=eout[k]['survivor_ids'],null_survivor_ids=[nout[4*k+i]['survivor_ids'] for i in range(4)]))
    p=Fraction(sum(math.comb(b+c,t) for t in range(b,b+c+1)),2**(b+c))
    result=dict(candidate=model,eye_entries=len(own),eye_survivors=sum(bool(z['survivor_ids']) for z in eout),eye_keys=sum(len(z['survivor_ids']) for z in eout),null_entries=4*len(own),null_survivors=sum(bool(z['survivor_ids']) for z in nout),null_keys=sum(len(z['survivor_ids']) for z in nout),paired_b=b,paired_c=c,ties=ties,exact_p_numerator=p.numerator,exact_p_denominator=p.denominator,exact_p=float(p),strict_threshold=.01/plan['K'],signal=float(p)<.01/plan['K'],rows=rows,counter=erec)
    # All survivor roots and20random dead entries from each side are rechecked.
    rng=random.Random(1044920000+mi)
    dead_e=[k for k,z in enumerate(eout) if not z['survivor_ids']];dead_n=[k for k,z in enumerate(nout) if not z['survivor_ids']]
    assert len(dead_e)>=20 and len(dead_n)>=20,'Need20deadentries for declared check'
    selected_e=sorted(set(rng.sample(dead_e,20)+[k for k,z in enumerate(eout) if z['survivor_ids']]))
    selected_n=sorted(set(rng.sample(dead_n,20)+[k for k,z in enumerate(nout) if z['survivor_ids']]))
    ep=[packet(parent,configurations(model)[own[k]['config']]['q']) for k in selected_e]
    np=[]
    for k in selected_n:
        entry=own[k//4];ct=read(entry_nulls[(entry['j'],k%4)])['ciphertext'];np.append(packet(ct,configurations(model)[entry['config']]['q']))
    epout,echeck=batch('physical_eyes_'+model,ep,engine='physical');npout,ncheck=batch('physical_nulls_'+model,np,engine='physical')
    assert all(z['survivor_ids']==eout[k]['survivor_ids'] for z,k in zip(epout,selected_e))
    assert all(z['survivor_ids']==nout[k]['survivor_ids'] for z,k in zip(npout,selected_n))
    check=dict(candidate=model,status='AGREES',dead_eye_checked=20,dead_null_checked=20,all_survivors_checked=True,selected_eye=selected_e,selected_null=selected_n,eye=echeck,null=ncheck)
    checks.append(check);result['physical_check']=check;result['status']='OPEN_SURVIVORS' if result['eye_survivors'] else 'EYE_EMPTY'
    summaries.append(result);write(R/f'EYE_COUNTS_{model}1044.json',result)
    clock('stage3_candidate_complete',candidate=model,eye_survivors=result['eye_survivors'],null_survivors=result['null_survivors'],p=float(p))
write(R/'EYE1044.json',dict(status='COMPLETE',K=plan['K'],strict_threshold=.01/plan['K'],candidates=summaries,physical_checks=checks,readable_text_observed=False,text_or_key_outputs=0,stage4_candidates=[s['candidate'] for s in summaries if s['eye_survivors']],scope='Exact finite prior counts only. Empty results exclude these finite complete-key menus for the959framing, not the A4 family or other plaintexts.'))
with (ROOT/'notes/MARATHON79_20261105.md').open('a') as f:
    f.write('\nStage 3 protocols were committed and pushed before the first Eye payload read. All matched-null counts were sealed and pushed before any Eye count. Equal naming aliases are merged (RINGHEAP26unique, others32each);122Eye entries and488null entries each enumerate all729roots. Twenty dead Eye and20dead null entries per candidate, plus all survivors, are independently checked in physical positions.\n')
    for s in summaries:f.write(f"\n* {s['candidate']}: Eye {s['eye_survivors']}/{s['eye_entries']}, null {s['null_survivors']}/{s['null_entries']}, exact paired p={s['exact_p_numerator']}/{s['exact_p_denominator']}; strict threshold0.0025.\n")
clock('stage3_complete',stage4_candidates=[s['candidate'] for s in summaries if s['eye_survivors']])
checkpoint('stage3 complete nulls-first Eye counts and independent physical replay')
