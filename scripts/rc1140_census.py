"""FREEZE1140, one original Eye import, complete paid-domain censuses."""
from rc1140_power import *
from rc1140_chain_repair import envelope_keys
from rc1140_context import mask as context_mask,minimal_context

def run_census(m,ct):
 return census_context(m['model'],ct) if m['family']=='1137' else batch(m['family'],m['mask'],ct)
def core_for(m,row):return minimal_context(m['model'],row) if m['family']=='1137' else minimal35(m['family'],m['mask'],row)

def prepare():
 clock('stage3_admission_before');build();build_batch();assert read(R/'POWER1140.json')['status']=='POWERED';rt=read(R/'REDTEAM1140.json');assert rt['status'] in ['AGREES','RED_TEAM_DISAGREES'];rows=inventories();members=[dict(id=r['id'],family=r['family'],mask=r['mask'],reason='1135_SOURCE_CONTRACT_ONLY') for r in rows if r['status']=='SOURCE_SCREEN_REJECTED'];assert len(members)==6664
 members += [dict(id='1137_'+r['design'],family='1137',model=r['design'],reason='1137_SOURCE_CONTRACT_ONLY') for r in read(R95/'KILL_TABLE1137.json')['rows'] if r['screen']=='1054'];assert len(members)==6681
 for m in rt.get('conservative_Stage3_carry',[]):members.append(dict(m,reason='PROVISIONAL_PREFIX_LEAD_CONSERVATIVE_CARRY'))
 for r in rt.get('re_admitted',[]):
  m=dict(id=r['id'],family=r['cls'],reason='RED_TEAM_DISAGREES');m['model' if r['cls']=='1137' else 'mask']=r['model'];members.append(m)
 members=list({m['id']:m for m in members}.values());write(G/'census_inventory.json',members);facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];core=read(R35/'ORDERED_INVENTORY1135.json')['ordered_cores'][0];prefix=[f['glyph'] for f in core];allowed,_=envelope_keys([[0,u,v] for u in range(1,83) for v in range(83)],facts);allowedset=set(map(tuple,allowed));records=[];survivors=[];op=G/'admission_rows.jsonl';op.write_text('')
 for i,m in enumerate(members):
  tick=time.monotonic();isnew=m['family']=='1137';model=m.get('mask',m.get('model'));res=partial(m['family'],model,prefix,cap=30);assert res['status']=='COMPLETE';keys=res['keys'];prefix_count=len(keys)
  if not isnew:keys=[k for k in keys if tuple(k) in allowedset]
  row=dict(member=m,domain=27224 if isnew else 6806,prefix_keys=prefix_count,core_keys=len(keys),pair_screen='Sound universal83x83relation; no negative credit' if isnew else 'Independent241fact no-double chart envelope',status='CORESCREEN2_EXCLUDED' if not keys else 'CORE_OPEN')
  if keys:
   if isnew:w=context_mask(model,cap=10)
   else:
    pt=[[0]*49,[0]*49]
    for t,equal in enumerate(MASK):
     if not equal:pt[1][t]=2
    ct=literal35(m['family'],model,[1,0],pt);assert [a==b for a,b in zip(*ct)]==MASK;w=dict(status='FEASIBLE',plaintext=pt,ciphertext=ct,key=[1,0])
   wp=G/f'answers/mask_{m["id"]}.json';write(wp,w);row['mask']=pin(wp);row['mask_status']=w['status'];row['status']='ADMITTED' if w['status']=='FEASIBLE' else 'ADMITTED_CONSERVATIVE_MASK_UNKNOWN';survivors.append(m)
  row['seconds']=time.monotonic()-tick
  with op.open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  records.append(row)
  if (i+1)%500==0:print('ADMISSION',i+1,len(members),len(survivors),flush=True)
 counts={f:dict(input=sum(r['member']['family']==f for r in records),CORESCREEN2_excluded=sum(r['member']['family']==f and r['status']=='CORESCREEN2_EXCLUDED' for r in records),CORESCREEN2_open=sum(r['member']['family']==f and r['core_keys']>0 for r in records),MASKSAT_feasible=sum(r['member']['family']==f and r.get('mask_status')=='FEASIBLE' for r in records),MASKSAT_unknown=sum(r['member']['family']==f and 'mask_status' in r and r['mask_status']!='FEASIBLE' for r in records)) for f in ['FINITE','DECK','1137']}
 write(G/'admitted_members.json',survivors);write(R/'ADMISSION1140.json',dict(status='COMPLETE',counts=counts,total_input=len(members),original_contract_failures=6681,conservative_carry=len(members)-6681,re_admitted=len(rt.get('re_admitted',[])),survivors=len(survivors),inventory=pin(G/'census_inventory.json'),details=pin(op),admitted_inventory=pin(G/'admitted_members.json'),new_Eye_imports=0,scope='1054contract failures bypass only1054. CORESCREEN2is the independently rebuilt necessary241fact envelope plus exact common reset9cellprefix. The1137adapter uses a universal sound pair envelope; only its exact ordered prefix can exclude. Positive MASKSATwitnesses cover all49projectedcells; a restricted positive-search cap remains UNKNOWN and is conservatively carried to the full census. Every whole Eye census restores the full paid naming/mechanical domain.'))
 clock('stage3_admission_complete',counts=counts,survivors=len(survivors));checkpoint('stage3 exact contract-failure inventory and independently rebuilt admission chain')

def price_freeze():
 clock('stage3_price_before');build();build_batch();prepare_detector();members=read(G/'admitted_members.json');parents=[read(G/f'answers/wrong_parent_{i}.json')['ciphertext'] for i in range(2)];sample=members[:12]+[m for m in members if m['family']=='1137'];sample=list({m['id']:m for m in sample}.values());prices=[]
 for i,m in enumerate(sample):
  ct=parents[i%2];tick=time.monotonic();call=run_census(m,ct);assert call['status']=='COMPLETE';proof=core_for(m,ct[0]);assert proof['status']=='UNSAT',proof;prices.append(dict(id=m['id'],family=m['family'],seconds=time.monotonic()-tick,keys=len(call['solutions']),core=len(proof['cells'])))
 conservative=2*max([r['seconds'] for r in prices] or [.1]);write(R/'PRICE1140.json',dict(samples=prices,seconds_per_design_conservative=conservative,forecast_seconds=len(members)*conservative,compute_ceiling_seconds=3600,source='Fresh wrong-design natural-prose plants, no new Eye import. One complete census and independent minimal core per price case; multiply measured max by2and add four complete null calls in forecast.',forecast_with_null_allowance_seconds=len(members)*conservative*5))
 freeze=dict(status='FROZEN_BEFORE_SINGLE_ORIGINAL_EYE_IMPORT',members=pin(G/'admitted_members.json'),admission=pin(R/'ADMISSION1140.json'),price=pin(R/'PRICE1140.json'),power=pin(R/'POWER1140.json'),controls=pin(R/'BATCH_CONTROLS1140.json'),code=[pin(p) for p in sorted((ROOT/'scripts').glob('rc1140_*')) if p.is_file()],batch_binary=pin(G/'batch.dylib'),independent_binary=pin(G/'literal_cached.dylib'),packet_sha256=read(R/'PINS1140.json')['packet_metadata_sha256'],framing='933/959:originalc0removed,originalc1onward;9independentresets;A27fixed;publicbodychartsafter49;emitthenadvance.',full_domain={'1135':6806,'1137':27224},caps=dict(census_seconds=30,core_query_seconds=30,total_charged_compute_seconds=3600),strict_Eye_nulls=list(range(1140350000,1140350004)),strict_null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),owner_rule=read(R/'PINS1140.json')['owner_rule'],gate_seeds=list(range(1140400000,1140400004)),gate_nulls=list(range(1140450000,1140450004)),gate_condition='Only complete EyeOPENdesigns. Freeze fresh4plants and4strictnulls under same publicdesign,framing,consumer,30sbudget andSELECTOR1076beforegeneratingthem;sealalloutputsandselections before answerreveal. >=3of4>=98%withcertifiedciphertext-equivalentresiduals,allkeysre-encryptallmessages,andallnullsno readable text. Uniqueplaintextrequires exact. Onlythen score/decode the complete Eyelegalset with unchangedA27v3.',schedule='All admitted IDslexicographic,one numericalworker. Stopon actual charged3600s with240sreserve; any remaining or uncertain design becomes REQUEST_DRAFT_1140_READY. No fitted Eye plaintext selection before owner gate.',new_Eye_imports_so_far=0)
 write(R/'FREEZE1140.json',freeze);checkpoint('stage3 push FREEZE1140 priced complete affine census before one original Eye import');rel=str((R/'FREEZE1140.json').relative_to(ROOT));assert subprocess.check_output(['git','show','origin/main:'+rel],cwd=ROOT)==(R/'FREEZE1140.json').read_bytes()

def import_once():
 clock('stage3_single_Eye_import_before');assert not (R/'EYE_IMPORT_STARTED1140.json').exists();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();write(R/'EYE_IMPORT_STARTED1140.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=head,allowance=1));raw=(ROOT/'data/derived/messages.json').read_bytes();digest=hashlib.sha256(raw).hexdigest();assert digest=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:] for n in names];p=G/'inputs/EYE_INPUT1140.json';write(p,dict(ciphertext=ct));assert pin(p)['sha256']==read(R/'FREEZE1140.json')['packet_sha256'];assert list(map(len,ct))==L;nulls=[]
 for i in range(4):
  child,cert=strict_null(ct,1140350000+i);p=G/f'inputs/EYE_NULL_{i}.json';cp=R/f'EYE_NULL_{i}_CERT1140.json';write(p,dict(ciphertext=child));write(cp,cert);nulls.append(dict(seed=1140350000+i,input=pin(p),certificate=pin(cp)))
 write(R/'EYE_IMPORT1140.json',dict(original_imports=1,raw_sha256=digest,packet=pin(G/'inputs/EYE_INPUT1140.json'),freeze_commit=head,nulls=nulls));checkpoint('stage3 single framed Eye import and four strict parent-null commitments')

def census():
 clock('stage3_Eye_census_before');build();build_batch();members=sorted(read(G/'admitted_members.json'),key=lambda m:m['id']);eye=read(G/'inputs/EYE_INPUT1140.json')['ciphertext'];nulls=[read(G/f'inputs/EYE_NULL_{i}.json')['ciphertext'] for i in range(4)];op=G/'census_rows.jsonl';op.write_text('');records=[];remainder=[];tick=time.monotonic()
 for i,m in enumerate(members):
  if time.monotonic()-tick>=3360:remainder=members[i:];break
  start=time.monotonic();call=run_census(m,eye);out=G/f'outputs/EYE_{m["id"]}.json';write(out,call);proof=None
  verdict='UNKNOWN' if call['status']!='COMPLETE' else 'OPEN' if call['solutions'] else 'EMPTY_PENDING_CORE'
  if verdict=='EMPTY_PENDING_CORE':
   proof=core_for(m,eye[0]);verdict='DEAD' if proof['status']=='UNSAT' and proof.get('deletion_minimal') else 'UNKNOWN_EMPTY_CORE_CAP'
   cp=G/f'outputs/CORE_{m["id"]}.json';write(cp,proof)
  nr=[]
  for j,ct in enumerate(nulls):
   nc=run_census(m,ct);np=G/f'outputs/NULL_{j}_{m["id"]}.json';write(np,nc);same=bool(proof and proof.get('status')=='UNSAT' and all(ct[c['body']][c['clock']]==c['glyph'] for c in proof['cells']));status='UNKNOWN' if nc['status']!='COMPLETE' else 'OPEN' if nc['solutions'] else 'DEAD';assert not same or status=='DEAD';nr.append(dict(case=j,status=status,keys=len(nc['solutions']),tested=nc['tested'],same_locked_core=same,output=pin(np)))
  r=dict(member=m,verdict=verdict,domain=call['tested'],keys=len(call['solutions']),output=pin(out),core=None if proof is None else pin(cp),core_cells=None if proof is None else len(proof.get('cells',[])),nulls=nr,seconds=time.monotonic()-start,selected_plaintext=False);records.append(r)
  with op.open('a') as f:f.write(json.dumps(r,sort_keys=True)+'\n')
  if (i+1)%50==0:print('EYE',i+1,len(members),dict(collections.Counter(r['verdict'] for r in records)),round(time.monotonic()-tick,2),flush=True)
 charged=time.monotonic()-tick;unknown=[r['member'] for r in records if r['verdict'].startswith('UNKNOWN')]
 if remainder or unknown:write(R/'REQUEST_DRAFT_1140_READY.json',dict(status='READY_NOT_SUBMITTED',unrun=remainder,uncertified=unknown,forecast=pin(R/'PRICE1140.json'),reason='Actual3600second charged-compute ceiling or core query cap; no DEADcredit.'))
 write(R/'EYE_CENSUS1140.json',dict(status='COMPLETE' if not remainder and not unknown else 'BUDGET_OR_CERTIFICATE_REMAINDER',designs=len(records),counts=dict(collections.Counter(r['verdict'] for r in records)),by_family={f:dict(collections.Counter(r['verdict'] for r in records if r['member']['family']==f)) for f in ['FINITE','DECK','1137']},null_counts=dict(collections.Counter(n['status'] for r in records for n in r['nulls'])),same_core_null_calls=sum(n['same_locked_core'] for r in records for n in r['nulls']),core_sizes=dict(collections.Counter(r['core_cells'] for r in records if r['core_cells'] is not None)),open_members=[r['member'] for r in records if r['verdict']=='OPEN'],unknown=unknown,remainder=remainder,charged_compute_seconds=charged,ceiling_seconds=3600,details=pin(op),original_imports=1,owner_gate_runs=0,selected_Eye_decodes=0,scope='Exact finitepublicrules and paid affinenamings only. EveryDEADhas a complete census and independently literal-checked deletion-minimal core. Parentnulls lock those samecells and are not independentcalibration.'))
 clock('stage3_census_complete',counts=dict(collections.Counter(r['verdict'] for r in records)),charged_compute_seconds=charged);checkpoint('stage3 complete remaining-design Eye and strict null affine census with minimal cores')
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='prepare':prepare()
 elif mode=='freeze':price_freeze()
 elif mode=='import':build();prepare_detector();import_once()
 elif mode=='census':census()
