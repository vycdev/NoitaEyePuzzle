"""Frozen ungated exact rotor legality. Eye access occurs only inside run."""
from rd1155_common import *
from rd1155_admin import before,bounded
from rd1155_solver import classes,independent,literal
from rd1155_legality import exact
from rd1155_sources import TREE,GROUPS
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
defs(ROOT/'scripts/fv1148_count.py',{'random_packet'},globals())
COPY_EQ=[(bs[i],ss[i],bs[j],ss[j],34) for bs,ss in GROUPS for i in range(len(bs)) for j in range(i+1,len(bs))]
def selected(stage,ct,cl):
 if stage=='COPY':
  obs={(b,s+k) for i,s,j,t,n in COPY_EQ for b,s in [(i,s),(j,t)] for k in range(n)}
  # Actual prior-ciphertext masks are part of the full physical circuit.
  # Keeping every output constrained here ensures a returned key replays.
  if cl['stepping']=='CIPHERTEXT':obs=None
  return ct,obs,COPY_EQ
 if stage=='FIRST49':return [ct[0][:49]],None,[]
 return ct,None,[]
def worker(cid,stage,kind,case,cap):
 cl=next(c for c in classes() if c['id']==cid);p=G/f'inputs/{kind}_{case}.json';ct=read(p)['ciphertext'];view,obs,eq=selected(stage,ct,cl)
 o=exact(cl,view,cap=float(cap),observed=obs,equalities=eq)
 if o['status']=='SAT':
  o['key']['initials'] += [[0]*cl['rotors'] for _ in range(9-len(o['key']['initials']))]
  replay=independent(cl,o['key'],o['plaintext']);assert all(replay[b][t]==c for b,row in enumerate(view) for t,c in enumerate(row) if obs is None or (b,t) in obs)
  if obs is None:assert replay==view
  for i,s,j,t,n in eq:assert o['plaintext'][i][s:s+n]==o['plaintext'][j][t:t+n]
  o['checked_emissions']=sum(map(len,view)) if obs is None else len(obs)
  if stage=='WHOLE' and kind in ['Eye','Eye_parent_null']:
   from rd1155_readability import assess
   o['A27_v3']=assess(o['plaintext'])
   if o['A27_v3']['accepted_v3']:o['inspection_text']=[''.join(ABC[a] for a in row) for row in o['plaintext']]
 write(G/f'outputs/legal_{cid}_{stage}_{kind}_{case}.json',o)
def random_batch(cid,stage,kind,start,cap):
 for case in range(int(start),min(64,int(start)+8)):worker(cid,stage,kind,str(case),cap)
def relaxation_control(case):
 from rd1155_solver import draw_key
 from rd1155_controls import split
 case=int(case);ls=[[1],[2],[3],[1,1],[1,2],[2,1]][case];H=sum(ls);n=3;A=2;perms=list(itertools.permutations(range(n)));banks=list(itertools.permutations(range(n),A))
 cl=dict(path='FORWARD',rotors=1,stepping='ODOMETER',end='NONE');observed={(b,t) for b,k in enumerate(ls) for t in range(k) if (b+t)%2==0}
 eq=[(0,0,1,0,1)] if len(ls)==2 else [(0,0,0,ls[0]-1,1)]
 image=set()
 for bank in banks:
  for out in perms:
   for w in perms:
    for tail in itertools.product(range(n),repeat=len(ls)-1):
     key=dict(bank=list(bank),output=list(out),rotors=[list(w)],initials=[[d] for d in (0,)+tail],end=list(range(n)),cam=[])
     for ds in itertools.product(range(A),repeat=H):
      pt=split(list(ds),ls)
      if any(pt[i][s:s+k]!=pt[j][t:t+k] for i,s,j,t,k in eq):continue
      ct=independent(cl,key,pt,n);image.add(tuple(ct[b][t] for b,t in sorted(observed)))
 rows=[]
 for ds in itertools.product(range(n),repeat=H):
  ct=split(list(ds),ls);code=tuple(ct[b][t] for b,t in sorted(observed));o=exact(cl,ct,n=n,A=A,observed=observed,equalities=eq,cap=2)
  assert o['status']!='UNKNOWN',(case,ct,o);assert(o['status']=='SAT')==(code in image)
  rows.append(dict(ciphertext=ct,status=o['status']))
 write(G/f'outputs/relax_control_{case}.json',dict(status='PASS',case=case,lengths=ls,selected_cells=sorted(observed),equalities=eq,ciphertexts=3**H,rows=rows))
def precheck():
 before('stage3_legality_precheck')
 # Check fetched-byte freshness against metadata only; no scientific output
 # or ignored inventory from another lane is opened.
 metadata=[ROOT/p['path'] for p in read(R/'RESERVATIONS1155.json')['reservation_metadata']]
 prior=set()
 def collect(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if isinstance(v,str) and 'sha256' in k and re.fullmatch('[0-9a-f]{64}',v):prior.add(v)
    else:collect(v)
  elif isinstance(x,list):
   for v in x:collect(v)
 for p in metadata:collect(read(p))
 books=read(R/'SOURCES1155.json')['books'];hashes=[b[k]['sha256'] for b in books for k in ['raw','normalized']]
 assert len(set(hashes))==12 and not(set(hashes)&prior)
 write(R/'FRESH_HASH_AUDIT1155.json',dict(status='PASS',prior_metadata_hashes=len(prior),fresh_raw_normalized_hashes=hashes,disjoint=True,qualification='Post-fetch metadata audit before Eye freeze; book IDs were prospectively disjoint/reserved before generation. No other-lane ignored inventories are opened.'))
 cs=[]
 for case in range(6):
  c=bounded('rd1155_eye.py',['relaxation_control',str(case)]);assert c['status']=='DONE',c;cs.append(pin(G/f'outputs/relax_control_{case}.json'))
 c=bounded('rd1155_readability.py');assert c['status']=='DONE',c
 write(R/'LEGALITY_CONTROLS1155.json',dict(status='PASS',complete_reduced_selected_images=cs,source_circuit=pin(ROOT/'scripts/rd1155_legality.py'),scope='Six complete3contact selected-emission/equal-source images against independent physical enumeration. All seven full-size fixed-key circuits already checked in CONTROLS1155. Ciphertext-driven COPY keeps all emissions constrained, avoiding unphysical latent stepping witnesses.'))
 before('stage3_precheck_complete');checkpoint('stage3 synthetic selected-emission legality controls and pinned A27v3')
def freeze():
 before('stage4_before_freeze');assert read(R/'OWNER_GATE1155.json')['Eye_decodes_authorized']==0
 write(R/'FREEZE1155.json',dict(status='FROZEN_BEFORE_ONE_EYE_IMPORT',route='UNGATED_EXACT_LEGALITY_ONLY',frozen_model=read(R/'PINS1155.json')['rotor'],owner_gate=pin(R/'OWNER_GATE1155.json'),ladder=pin(R/'LADDER1155.json'),classes=[c['id'] for c in classes()],source_packet='generated/fd3_1150/inputs/EYE1150.json',packet_sha256=PACKET_SHA,framing='933/959; c0excluded; nine resets; lengths98,102,117,101,136,123,118,119,113.',stages=['COPY','FIRST49','WHOLE'],COPY=dict(equalities=COPY_EQ,law='Necessary selected-emission relaxation with eighteen literal plaintext-copy equalities at published relabelled-isomorph blocks. These equality premises are a source hypothesis, not mechanically proved plaintext. Ciphertext-driven classes constrain full emission packet so physical prior-ciphertext stepping replays. UNSAT here excludes only this copy-source contract.'),FIRST49='First49cells of firstbody, no crib, source-tree or copy equality. Mechanical prefix legality; SAT is censored at49, not a full decode.',WHOLE='All1027cells, arbitrary A27plaintext, no imposed opening/copy equalities. Exact mechanical class membership; UNSAT excludes only the named frozen model.',order='All7COPY, then all7FIRST49, then all7WHOLE; all4Eye-parentnulls on all21class/stage tests. No class selected by outputs.',calibration='64iid plus64opening-conditioned random packets for each settled Eye class/stage verdict. Same128inputs reused across classes; no independent pvalue claim. Unsettled Eye calls do not acquire a random rate of zero.',calibration_seeds=list(range(1155260000,1155260064)),eye_parent_null_seeds=list(range(1155300000,1155300004)),budgets=dict(total_stage_seconds=900,Eye_seconds=5,parent_null_seconds=1,random_seconds=.25,outer_seconds=60),timeouts='Every outer/CPcap is CAPPED/UNKNOWN, never rejection. Unrun calibration at stage cap remains explicitly unrun.',selection='First exact legal key under fixed solver seed1155. No language optimization or readable recovery authorized. A27v3 report-only for complete physical witnesses.',pins=[pin(ROOT/'scripts'/p) for p in ['rd1155_common.py','rd1155_admin.py','rd1155_eye.py','rd1155_legality.py','rd1155_solver.py','rd1155_nulls.py','rd1155_metrics.cpp','rd1155_readability.py']],controls=pin(R/'LEGALITY_CONTROLS1155.json'),scorer=pin(R/'READABILITY1155.json')))
 checkpoint('stage4 FREEZE1155 before one ungated Eye legality import')
def invoke(cid,stage,kind,case,cap):
 c=bounded('rd1155_eye.py',['worker',cid,stage,kind,str(case),str(cap)],seconds=60);p=G/f'outputs/legal_{cid}_{stage}_{kind}_{case}.json'
 if c['status']=='CAPPED':write(p,dict(status='UNKNOWN',execution_status='CAPPED',reason='OUTER60SECOND_CAP',seconds=c['seconds']))
 else:assert c['status']=='DONE',c
 return dict(class_id=cid,stage=stage,kind=kind,case=case,output=pin(p),outer=c)
def prepare_inputs():
 assert not (R/'EYE_IMPORT_STARTED1155.json').exists();write(R/'EYE_IMPORT_STARTED1155.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),owned_cache_imports=1,original_file_reads=0))
 p=ROOT/'generated/fd3_1150/inputs/EYE1150.json';raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
 # One physical read of the historical cache; retain its bytes verbatim.
 (G/'inputs/Eye_0.json').write_bytes(raw);Eye=json.loads(raw);ct=Eye['ciphertext'];assert list(map(len,ct))==L
 from rd1155_nulls import make
 nulls=[]
 for i in range(4):
  child,cert=make(ct,1155300000+i);assert child is not None,cert;p=G/f'inputs/Eye_parent_null_{i}.json';write(p,dict(ciphertext=child,seed=1155300000+i));nulls.append(dict(input=pin(p),certificate=cert))
 for case in range(64):
  for cond in [False,True]:write(G/f'inputs/{"opening_conditioned" if cond else "iid"}_{case}.json',dict(ciphertext=random_packet(1155260000+case,cond),seed=1155260000+case))
 write(R/'EYE_INPUT_SEAL1155.json',dict(parent=pin(G/'inputs/Eye_0.json'),nulls=nulls,random_inputs=[pin(G/f'inputs/{kind}_{case}.json') for kind in ['iid','opening_conditioned'] for case in range(64)]))
def run():
 before('stage4_before');freeze()
 assert subprocess.check_output(['git','show','HEAD:results/rotdec_1155_20261107/FREEZE1155.json'],timeout=60)==(R/'FREEZE1155.json').read_bytes()
 started=time.monotonic();c=bounded('rd1155_eye.py',['prepare_inputs']);assert c['status']=='DONE',c
 jobs=[];settled=[]
 for stage in ['COPY','FIRST49','WHOLE']:
  for cl in classes():
   assert time.monotonic()-started<800,'STAGE_TIME_RESERVE'
   job=invoke(cl['id'],stage,'Eye',0,5);jobs.append(job);o=read(ROOT/job['output']['path'])
   if o['status'] in ['SAT','UNSAT']:settled.append((cl['id'],stage))
   for case in range(4):jobs.append(invoke(cl['id'],stage,'Eye_parent_null',case,1))
   write(R/'EYE_PROGRESS1155.json',dict(jobs=jobs,seconds=time.monotonic()-started))
 for cid,stage in settled:
  for kind in ['iid','opening_conditioned']:
   for start in range(0,64,8):
    remain=900-(time.monotonic()-started)
    if remain<20:break
    c=bounded('rd1155_eye.py',['random_batch',cid,stage,kind,str(start),'.25'],seconds=min(60,remain-1))
    assert c['status']=='DONE',c
    for case in range(start,start+8):jobs.append(dict(class_id=cid,stage=stage,kind=kind,case=case,output=pin(G/f'outputs/legal_{cid}_{stage}_{kind}_{case}.json')))
 write(R/'EYE_OUTPUT_SEAL1155.json',dict(status='SEALED_BEFORE_READOUT',jobs=[{k:v for k,v in j.items() if k!='outer'} for j in jobs],seconds=time.monotonic()-started,settled_Eye_rows=settled,one_original_cache_read=True,gated_decodes=0))
 checkpoint('stage4 seal ungated Eye legality outputs before readout')
 grade();before('stage4_complete');checkpoint('stage4 Eye legality verdicts and calibrated or unresolved rates')
def grade():
 seal=read(R/'EYE_OUTPUT_SEAL1155.json');rows=[];rates=[]
 for cl in classes():
  for stage in ['COPY','FIRST49','WHOLE']:
   for kind,count in [('Eye',1),('Eye_parent_null',4)]:
    for case in range(count):
     p=G/f'outputs/legal_{cl["id"]}_{stage}_{kind}_{case}.json';o=read(p);r=dict(class_id=cl['id'],stage=stage,kind=kind,case=case,status=o['status'],seconds=o['seconds'],output=pin(p),route='UNGATED_EXACT_LEGALITY')
     for k in ['literal_reencrypts','selected_emissions_reencrypt','full_reencrypts','checked_emissions','A27_v3','inspection_text']:
      if k in o:r[k]=o[k]
     rows.append(r)
   rate=dict(class_id=cl['id'],stage=stage)
   for kind in ['iid','opening_conditioned']:
    statuses=[read(G/f'outputs/legal_{cl["id"]}_{stage}_{kind}_{case}.json')['status'] if (G/f'outputs/legal_{cl["id"]}_{stage}_{kind}_{case}.json').exists() else 'NOT_RUN_UNSETTLED_OR_STAGE_CAP' for case in range(64)]
    rate[kind]=dict(SAT=statuses.count('SAT'),UNSAT=statuses.count('UNSAT'),CAPPED=statuses.count('UNKNOWN'),NOT_RUN=statuses.count('NOT_RUN_UNSETTLED_OR_STAGE_CAP'),trials=64)
   rates.append(rate)
 write(R/'EYE_VERDICTS1155.json',dict(status='COMPLETE_DECLARED_CALLS',rows=rows,random_rates=rates,gated_decodes=0,readable_full_witnesses=[r for r in rows if r.get('A27_v3',{}).get('accepted_v3')],qualification='Every cap is UNKNOWN. COPYdepends on explicit literal-source-copy premises; FIRST49is prefix-censored; WHOLEalone tests the full arbitrary-A27mechanical class. A rejection shared by iid/opening-conditioned random packets would not be Eye-specific. Absent calibration is never reported as0/64.'))
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
