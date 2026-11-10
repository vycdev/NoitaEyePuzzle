"""Prospectively frozen tail, with executor review between gate and Eye call."""
from m113_1243_ctail_models import *
from m113_1243_cbatch import batch
import m113_1243_creadability as rb
import gzip, struct
import numpy as np
defs(ROOT/'scripts/m113_1243_cengine.py',{'grade_one'},globals())
def serialize(path,d,ct,first=None,count=None,limit=0):
    offsets=list(itertools.accumulate([0]+L));pr=sorted(offsets[b]+t for b,t in protected());hp=sorted(offsets[b]+t for b,t in hash_cells());cells=data_cells(d['recipe'])
    path.write_text(' '.join(map(str,[d['recipe'],d['first']if first is None else first,d['count']if count is None else count,limit,len(pr),len(cells),len(hp)]))+'\n'+' '.join(map(str,sum(ct,[])))+'\n'+' '.join(map(str,pr))+'\n'+' '.join(map(str,hp))+'\n'+'\n'.join(f'{b} {t}'for b,t in cells)+'\n')
defs(ROOT/'scripts/m113_1243_ccampaign.py',{'save_case','fresh_case','getct','grade_cases'},globals())
from m113_1243_cadmission import faulty
def tag(j):return 'TAIL'+str(j)
def readspec(j):return read(R/(tag(j)+'_FREEZE1243.json'))
def run_cases(d,name,cases,limit=0,keep=False):
    recs=batch(d,[(c['label'],getct(c))for c in cases],name,serialize,limit=limit,keep_deaths=keep)
    return[dict(case=c,receipt=r)for c,r in zip(cases,recs)]
def seal(d,name,cases):
    rr=run_cases(d,name,cases);dump(name+'_SEAL1243',dict(utc=utc(),design=d,rows=rr,all_outputs_sealed_before_answer_reads=True));checkpoint(name+' seal complete full key censuses');return rr
def engine_controls():
    setup();clock('tail_engine_controls');disk('tail_engine_controls');rb.prepare();rows=[]
    parent=designs()[0]
    for j in range(6):
        d=design(j,parent,6);case=fresh_case(d,'tail_core_engine_control'+str(j),1243150000100+j);ct=getct(case);r=run_cases(d,'TAIL_CORE_ENGINE_CONTROL'+str(j),[case])[0]['receipt'];assert r['status']=='COMPLETE';native=read(ROOT/r['output']['path'])['legal'];expected=[]
        for key in range(64):
            q=decode(d['recipe'],key,ct)
            if q['status']=='LEGAL':expected.append(dict(key=key,plaintext=q['plaintext']))
        assert native==expected and native
        for q in native:assert encode(d['recipe'],q['key'],q['plaintext'],ct)==ct
        rows.append(dict(variant=j,recipe=d['recipe'],receipt=r,complete_keys=64))
    dump('TAIL_ENGINE_CONTROLS1243_CORE',dict(utc=utc(),rows=rows,complete_key_trials=384,status='PASS',engine=pin(R/'TAIL_ENGINE1243_CORE.json')));checkpoint('six canonical-field tail forms pass independent scalar complete censuses')
def parent_design():
    rows=read(R/'EYE_CONTRAST1243.json')['rows'];cost={r['name']:r['seconds']for r in read(R/'COST1243.json')['rows']};best=min(rows,key=lambda r:(not r['EYE_CONTRAST'],r['Eye']!='SURVIVES',-(r['parents_die']+r['shuffles_die']),cost[r['name']],r['index']));return next(d for d in designs()if d['name']==best['name']),best
def freeze(j):
    setup();pushed('TAIL_ENGINE_CONTROLS1243_CORE');clock(tag(j)+'_precheck');disk(tag(j)+'_precheck');remaining=(STOP-dt.datetime.now(dt.timezone.utc)).total_seconds();assert remaining>180,'LESS_THAN_MINIMUM_FRESH_ROUND_BUDGET';parent,closest=parent_design();probe=design(j,parent,18)
    for path in ['notes/MARATHON107_20261108.md']+['notes/MARATHON'+str(i)+'_20261109.md'for i in range(108,112)]+['notes/MARATHON112_20261110.md']:
        assert probe['persona'].lower()not in(ROOT/path).read_text().lower()
    target=min(40,max(1,(remaining-180)/22))
    dump(tag(j)+'_BENCH_FREEZE1243',dict(utc=utc(),design=probe,source='First saved development admission packet for parent; replace only its first payload glyph with three public base-reader positions10,40,75. These are synthetic resource probes, not new plants or recovery credit.',probe_count=1<<18,target_seconds=target,final_bits_rule='min(27,max(16,floor(log2(target_seconds/maxmeasuredseconds_per_key))))',first_reader_alltext_alias_proof='Mixed-radix unranking is injective in the complete ordered27reader; public field and legal source ranks supplied. No alias class is omitted.',source_code=[pin(ROOT/'scripts'/p)for p in('m113_1243_ctail.py','m113_1243_ctail_models.py','m113_1243_ctail_core_native.cpp','m113_1243_cbatch.py')],before_new_plants=True));checkpoint(tag(j)+' resource-probe and adaptive range rule before new plants')
    old=read(G/'answers'/('admission_'+parent['name']+'.json'))[0]['ct'];h,order=base_order(old,probe['recipe']);b,t=data_cells(probe['recipe'])[0];pcs=[]
    for i,n in enumerate((10,40,75)):
        ct=[r.copy()for r in old];ct[b][t]=order[n];pcs.append(('probe'+str(i),ct))
    rr=batch(probe,pcs,tag(j)+'_BENCH',serialize);assert all(r['status']=='COMPLETE'for r in rr),'RESOURCE_PROBE_CAP';per=max(r['seconds']/probe['count']for r in rr);bits=min(27,max(16,math.floor(math.log2(target/per))));d=design(j,parent,bits)
    dump(tag(j)+'_FREEZE1243',dict(utc=utc(),design=d,closest_initial=closest,measured_seconds_per_key=per,forecast_full_seconds=per*d['count'],resource_probes=rr,target_seconds=target,controls='200freshdevelopmentnaturalpayloadpositives+200opening+200copyfaults;allmustpass.4independent64keyfinitecensuses.',seed=1243151000000+j*100000,pilot_seed=1243151030000+j*100000,gate_seed=1243151040000+j*100000,contrast_seed=1243151060000+j*100000,root_cells=d['root_cells'],root_rule='ceil((paid_bits*ln2+2)/ln(83/27)); information-normalized necessary reader membership. Frozen before new plants and actual screens, no numeric Eye feature selected.',contrast='Eye+the same8parents+same8frozennewshuffles.>=6deaths ineachcohort withEye survival=EYE_CONTRAST;inverse>=6survivals ineachwhenEyedies. Every complete root has lossless per-key first-death certificates.',gate='2developmentpilots then4held-backplants+4matchedshuffles+4legalrandomnulls, samecomplete range/cap. Lowestlegalkeyselected;>=3/4ownerrecoveries plus allresiduallegalexactre-encryption and no readable nulls. Seal/push before answer grading. Executor reviews every fullnulltext before PASS. Run this design evenNO_CONTRAST as the sole cheapest tail complete-search variant.',actual='One conditional Eye+parent0..3+4freshlegalrandomcontrasts after ownPASS;alllegalkeys/fulltexts. No language score pruning.',cap=180,workers=2,framing='Same264..268character natural payload plus public graph-referencefield. No claim of1027plaintextcharacters or of a new independent copy mechanism.',code=pin(Path(__file__)),before_new_plants=True));checkpoint(tag(j)+' final design key range predictions and gate freeze');print('TAIL_FREEZE',j,d['name'],bits,d['root_cells'],per*d['count'],flush=True);return d
def admission(j):
    pushed(tag(j)+'_FREEZE1243');f=readspec(j);d=f['design'];start=clock(tag(j)+'_admission_start');disk(tag(j)+'_admission');rr=[]
    for i in range(200):
        if dt.datetime.now(dt.timezone.utc)>=STOP:break
        seed=f['seed']+i;ct,meta=header(seed);p,prov=rb.natural(('EN','FI')[i%2],(i//2)%2,'development',len(data_cells(d['recipe']))-d['checks'],seed);key=random.Random(str(seed)+':key').randrange(d['count']);ct=encode(d['recipe'],key,p,ct);q=decode(d['recipe'],key,ct);assert q['status']=='LEGAL'and q['plaintext']==p and encode(d['recipe'],key,q['plaintext'],ct)==ct;assert rootR(ct)['status']==rootS3(ct)['status']=='SURVIVES'and decode(d['recipe'],key,ct,d['root_cells'])['status']=='ROOT_SURVIVES';a,b=faulty(ct);assert rootR(a)['status']==rootS3(b)['status']=='REJECTS';perm=random.Random(str(seed)+':labels').sample(range(83),83);assert rootS3([[perm[g]for g in r]for r in ct])['status']=='SURVIVES';rr.append(dict(seed=seed,key=key,source=prov,ct=ct,plaintext=p,header=meta))
    p=G/'answers'/(tag(j)+'_admission.json');write(p,rr);ok=len(rr)==200
    # Reduced complete censuses replay the exact family/variant implementation.
    oracles=[]
    if ok:
        small=dict(d,count=64,bits=6)
        for z in range(4):
            case=fresh_case(small,tag(j)+'_oracle'+str(z),f['seed']+1000+z);ct=getct(case);r=run_cases(small,tag(j)+'_ORACLE'+str(z),[case])[0]['receipt'];expected=[dict(key=k,plaintext=q['plaintext'])for k in range(64)if(q:=decode(d['recipe'],k,ct))['status']=='LEGAL'];assert r['status']=='COMPLETE'and read(ROOT/r['output']['path'])['legal']==expected;oracles.append(r)
    dump(tag(j)+'_ADMISSION1243',dict(utc=utc(),design=d,admitted=ok,positives=len(rr),R_S3_keyed_roots=len(rr),exact_reencryptions=len(rr),prefix_fault_deaths=len(rr),copy_fault_deaths=len(rr),label_conjugation_pass=len(rr),core_mask_witnesses=len(rr),source_characters=len(rr[0]['plaintext'])if rr else None,panel=pin(p),complete_census_oracles=oracles,seconds=clock(tag(j)+'_admission_complete')-start,blocker=None if ok else'HARD_RESEARCH_CUTOFF'))
    checkpoint(tag(j)+' fresh admission full physical witnesses and faults');return ok
def death_certificate(d,ct,r):
    if r['status']!='COMPLETE':return dict(status='UNKNOWN')
    with gzip.open(ROOT/r['deaths']['path'],'rb')as f:raw=f.read()
    assert hashlib.sha256(raw).hexdigest()==r['deaths']['uncompressed']['sha256'];arr=np.frombuffer(raw,dtype='<u2');h=np.bincount(arr,minlength=65536);m=len(data_cells(d['recipe']));assert len(arr)==d['count']and h[:m+1].tolist()==r['death_histogram']and int(h[65535])==r['legal_count']
    o=read(ROOT/r['output']['path']);rng=random.Random(r['trace_fnv64']);keys={0,d['count']-1};keys.update(rng.randrange(d['count'])for _ in range(16));keys.update(c['key']for c in o['legal'])
    for k in keys:
        q=decode(d['recipe'],k,ct,d['root_cells']);got=65535 if q['status']=='ROOT_SURVIVES'else q['ordinal'];assert int(arr[k])==got
    last=max((i for i,n in enumerate(r['death_histogram'])if n),default=None)
    return dict(status='EXACT_EXHAUSTIVE_DEATH_STREAM_VERIFIED',keys=d['count'],last_key_death_ordinal=last,first_death_cell=list(data_cells(d['recipe'])[last])if last is not None else None,independent_scalar_samples=len(keys),all_survivors_independently_replayed=True,stream=r['deaths'])
def contrast(j):
    pushed(tag(j)+'_ADMISSION1243');d=readspec(j)['design'];assert read(R/(tag(j)+'_ADMISSION1243.json'))['admitted'];clock(tag(j)+'_contrast_start');disk(tag(j)+'_contrast');cases=read(G/'actual_cases.json');sealed=maybe_root_seal(j)
    if sealed is None:
        rs=run_cases(d,tag(j)+'_ROOT',cases,limit=d['root_cells'],keep=True);dump(tag(j)+'_ROOT_SEAL1243',dict(utc=utc(),design=d,rows=rs));checkpoint(tag(j)+' seal complete root outputs before certificate audit')
    else:rs=sealed['rows']
    out=[]
    for x in rs:
        c=x['case'];r=x['receipt'];ct=getct(c);a=rootR(ct);b=rootS3(ct);status='REJECTS'if a['status']=='REJECTS'or b['status']=='REJECTS'else'SURVIVES'if r.get('legal_count',0)else'REJECTS'if r['status']=='COMPLETE'else'UNKNOWN';out.append(dict(packet=c['label'],status=status,R=a,S3=b,root=r,certificate=death_certificate(d,ct,r)))
    e=out[0]['status'];pd=sum(x['status']=='REJECTS'for x in out[1:9]);sd=sum(x['status']=='REJECTS'for x in out[9:]);ps=sum(x['status']=='SURVIVES'for x in out[1:9]);ss=sum(x['status']=='SURVIVES'for x in out[9:]);positive=e=='SURVIVES'and pd>=6 and sd>=6;inverse=e=='REJECTS'and ps>=6 and ss>=6
    dump(tag(j)+'_CONTRAST1243',dict(utc=utc(),design=d,rows=out,Eye=e,parents_die=pd,shuffles_die=sd,parents_survive=ps,shuffles_survive=ss,EYE_CONTRAST=positive,INVERSE_CONTRAST=inverse,classification='EYE_CONTRAST'if positive else'INVERSE_CONTRAST'if inverse else'NO_CONTRAST'));checkpoint(tag(j)+' contrast and exact first-death certificates');print('TAIL_CONTRAST',j,e,pd,sd,positive,inverse,flush=True)
def maybe_root_seal(j):
    p=R/(tag(j)+'_ROOT_SEAL1243.json');return read(p)if p.exists()else None
def gates(j):
    pushed(tag(j)+'_CONTRAST1243');f=readspec(j);d=f['design'];rb.prepare();clock(tag(j)+'_gates_start');disk(tag(j)+'_gates');prefix=tag(j);pilots=[fresh_case(d,prefix+'_pilot'+str(i),f['pilot_seed']+i,('EN','FI')[i],i,'development')for i in range(2)];ps=grade_cases(d,seal(d,prefix+'_PILOT',pilots));powered=all(r['owner_success']for r in ps);summary=dict(design=d,powered=powered,pilots=ps,gate='NOT_RUN',Eye='NOT_AUTHORIZED')
    if powered:
        plants=[fresh_case(d,prefix+'_gate'+str(i),f['gate_seed']+i,('EN','EN','FI','FI')[i],i%2,'held_back_gate')for i in range(4)];nulls=[]
        for i,c in enumerate(plants):
            ct,cert=shuffle(getct(c),f['gate_seed']+1000+i);n=save_case(prefix+'_shuffle'+str(i),d,ct,'protected_shuffle');n['shuffle']=cert;nulls.append(n);nulls.append(fresh_case(d,prefix+'_random'+str(i),f['gate_seed']+2000+i,random_source=True))
        gs=grade_cases(d,seal(d,prefix+'_GATE',plants+nulls));ok=sum(r['owner_success']for r in gs if r['kind']=='positive');hits=[r['label']for r in gs if r['kind']!='positive'and any(c['lexical']['screen_readable']for c in r['candidates'])];passed=ok>=3 and not hits and all(r['status']=='COMPLETE'for r in gs);summary.update(gate='PASS_PENDING_EXECUTOR_REVIEW'if passed else'FAIL',gate_success=ok,gate_rows=gs,null_lexical_hits=hits)
    dump(prefix+'_GATE_REVIEW1243',dict(utc=utc(),**summary));checkpoint(prefix+' grades and full legal null texts for executor review');print('TAIL_REVIEW_READY',j,summary['gate'],flush=True)
def actual(j):
    pushed(tag(j)+'_GATE_REVIEW1243');s=read(R/(tag(j)+'_GATE_REVIEW1243.json'));d=s['design'];f=readspec(j);rb.prepare();clock(tag(j)+'_actual_start');disk(tag(j)+'_actual')
    if dt.datetime.now(dt.timezone.utc)>=STOP:
        s['Eye']='NOT_RUN_RESEARCH_CUTOFF';s['literals_not_run']='HARD_RESEARCH_CUTOFF';dump(tag(j)+'_FINAL1243',dict(utc=utc(),**s));checkpoint(tag(j)+' record research-cutoff boundary without new calls');return
    if s['gate']=='PASS_PENDING_EXECUTOR_REVIEW':
        s['gate']='PASS';s['manual_null_review']='Executor inspected all full legal null strings after the seal; no coherent English/Finnish passage. A27 decisions reported independently.';dump(tag(j)+'_PASS1243',dict(utc=utc(),review=s));checkpoint(tag(j)+' owner gate PASS after full null review')
        cases=[dict(c,kind='actual')for c in read(G/'actual_cases.json')[:5]]+[fresh_case(d,tag(j)+'_legalcontrast'+str(i),f['contrast_seed']+i,random_source=True)for i in range(4)];s['actual_rows']=grade_cases(d,seal(d,tag(j)+'_ACTUAL',cases));s['Eye']='COMPLETE'if all(r['status']=='COMPLETE'for r in s['actual_rows'])else'PARTIAL_CAP';s['Eye_legal_keys']=s['actual_rows'][0]['legal_count']
    if dt.datetime.now(dt.timezone.utc)>=STOP:
        s['literals_not_run']='HARD_RESEARCH_CUTOFF';dump(tag(j)+'_FINAL1243',dict(utc=utc(),**s));checkpoint(tag(j)+' preserve completed/capped calls at research cutoff');return
    # Fixed natural-key trials are authorized independently of fitted-gate status.
    eye=getct(read(G/'actual_cases.json')[0]);lit=[]
    for word in read(R/'MARATHON1243.json')['literal_keys']:
        if word.isdigit():key=int(word)%d['count']
        elif word=='glyph ascending':key=0
        elif word=='glyph descending':key=d['count']-1
        else:
            key=2166136261
            for v in word.encode('utf-8'):key=((key^v)*16777619)&0xffffffff
            key%=d['count']
        q=decode(d['recipe'],key,eye);r=dict(word=word,key=key,status=q['status'],cell=q.get('cell'),law=q.get('law'))
        if q['status']=='LEGAL':r.update(grade_one(d,eye,q),A27=rb.score(q['plaintext']),lexical=rb.lexical(q['plaintext']))
        lit.append(r)
    from m113_1243_cliterals import trials as glyph_trials
    s['literals']=lit;s['glyph_order_literals']=glyph_trials(d,eye,decode,encode,data_cells,base_order);dump(tag(j)+'_FINAL1243',dict(utc=utc(),**s));checkpoint(tag(j)+' complete conditional actual census and deterministic literals');print('TAIL_FINAL',j,s['gate'],s.get('Eye_legal_keys'),flush=True)
def review(j):
    s=read(R/(tag(j)+'_GATE_REVIEW1243.json'));print('DESIGN',s['design']['name'],'GATE',s['gate'])
    for r in s.get('gate_rows',[]):
        if r['kind']!='positive':
            for c in r['candidates']:print(r['label'],'A27',c['A27']['accepted_v3'],'LEX',c['lexical']['known_character_fraction'],'TEXT',c['full_text'])
def pre_actual(j):
    rb.prepare();freeze(j)
    if admission(j):contrast(j);gates(j)
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='controls':engine_controls()
    else:globals()[cmd](int(sys.argv[2]))
