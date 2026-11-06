"""Pushed pre-import freeze, single public Eye import and complete partition census."""
from cy1135_eye_engine import *
from cy1135_language import strict_null

def prepare():
 clock('stage3_eye_prepare_before');summary=read(R/'SCREEN_INITIAL_COMPLETE_1135.json');assert summary['survivors'];assert read(R/'POWER1135.json')['status']=='POWERED';assert read(R/'BATCH_CERTIFICATE_CONTROLS1135.json')['status']=='PASS';price=read(R/'PRICE1135.json');rows=sorted(summary['survivors'],key=lambda r:r['id']);per=price['conservative_seconds_per_design'];maximum=len(rows);chosen=rows;remainder=[]
 for part in range(2):write(G/f'eye_part_{part}.json',chosen[part::2])
 if remainder:write(R/'REQUEST_DRAFT_1135_READY.json',dict(status='READY_NOT_SUBMITTED',reason='Frozen conservative complete census/core forecast exceeds60minutecomputeceiling',remaining=len(remainder),members=remainder,seconds_per_design=per,forecast_seconds=len(remainder)*per,owner_gate_or_further_Eye_runs_not_authorized_by_this_draft=True))
 freeze=dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',admission=pin(R/'SCREEN_INITIAL_COMPLETE_1135.json'),controls=pin(R/'BATCH_CERTIFICATE_CONTROLS1135.json'),power=pin(R/'POWER1135.json'),price=pin(R/'PRICE1135.json'),selected=len(chosen),remainder=len(remainder),selected_inventory=[pin(G/f'eye_part_{p}.json') for p in range(2)],full_naming_domain=6806,mechanical_keys_per_design=1,forecast_seconds=len(chosen)*per,forecast_above_compute_ceiling=len(chosen)*per>3600,queue_policy='Freezeeveryadmissionsurvivorinrankorder;stopbyactualchargedworkerbudget,notbyanunexecutedforecast.AnyactualremainderbecomesREQUEST_DRAFT_1135_READY.',compute_ceiling=3600,worker_charged_budget_seconds=1700,workers_at_most=2,threads_each=1,source_rule=pin(R/'GRAMMAR1135.md'),codes=[pin(p) for p in sorted((ROOT/'scripts').glob('cy1135_*')) if p.is_file()],native=pin(G/'native_eye.dylib'),framed_packet_sha256=PACKET_SHA,framing='933:originalc1onward,c0removed,commonresetperbody,first49identitychart,fixedpublicbodychartsafter49,emitthenupdate,A27fixedsourceorder',null_seeds=list(range(1135300000,1135300004)),null_law='Unchanged strict1084:all detected spans/borders,first49,forks,histograms,no doubles;>=30changes;10000attempt cap',gate_seeds=list(range(1135400000,1135400004)),gate_nulls=list(range(1135450000,1135450004)),owner_rule=read(R/'PINS1135.json')['owner_rule'],selector_sha256=TABLE_SHA,A27_v3=V3_SHA,rank='All constructive maskwitnesseshaveequal49cellsizeandthesamepubliceven-actionpath;tieslexicographicdesignID.Nosampledkeydomain.',caps=dict(census_seconds=30,partial_seconds=10,certificate_total_seconds=60),verdicts=dict(DEAD='Complete6806namecensusisempty,andindependentphysical-cardpushcertifiesadeletion-minimalorderedcore.',OPEN='Complete6806namecensusnonempty;mustfreezeandpassfresh4plantowner_gatebeforeanyEyeplaintextselectionorA27score.',UNKNOWN='Anycap,incompletecensusoruncertifiedcoreearnsnoDEADcoverage.'),Eye_imports_so_far=0)
 write(R/'FREEZE1135.json',freeze);checkpoint('stage3 push FREEZE1135 full survivor naming census before sole Eye import')
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();assert subprocess.check_output(['git','show',head+':'+str((R/'FREEZE1135.json').relative_to(ROOT))],cwd=ROOT)==(R/'FREEZE1135.json').read_bytes();assert not (R/'EYE_READ_STARTED1135.json').exists(),'NO_SECOND_ORIGINAL_IMPORT'
 write(R/'EYE_READ_STARTED1135.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=head,allowance=1))
 raw=(ROOT/'data/derived/messages.json').read_bytes();digest=hashlib.sha256(raw).hexdigest();assert digest=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];packet=[data[n]['values'][1:] for n in names];ip=G/'inputs/EYE_INPUT1135.json';write(ip,dict(ciphertext=packet));assert sha(ip)==PACKET_SHA;assert list(map(len,packet))==L and [a==b for a,b in zip(packet[0][:49],packet[1][:49])]==MASK;assert all(lcp(packet[i],packet[j])==f for i,j,f in TREE)
 nulls=[]
 for i,seed in enumerate(freeze['null_seeds']):
  ct,cert=strict_null(packet,seed);p=G/f'inputs/EYE_NULL_{i}.json';cp=R/f'EYE_NULL_{i}_CERT1135.json';write(p,dict(ciphertext=ct));write(cp,cert);nulls.append(dict(case=i,seed=seed,input=pin(p),certificate=pin(cp)))
 write(R/'EYE_INPUT_RECEIPT1135.json',dict(raw_imports=1,raw_sha256=digest,packet=pin(ip),names=names,freeze_commit=head,strict_nulls=nulls));checkpoint('stage3 sole Eye import and four strict parent-null commitments before calls')

def worker(part):
 part=int(part);assert part in [0,1];attach();load_eye();freeze=read(R/'FREEZE1135.json');members_=read(G/f'eye_part_{part}.json');eye=read(G/'inputs/EYE_INPUT1135.json')['ciphertext'];nulls=[read(G/f'inputs/EYE_NULL_{i}.json')['ciphertext'] for i in range(4)];op=G/f'eye_part_{part}_results.jsonl';op.write_text('');tick=time.monotonic();done=[];draft=[]
 for index,m in enumerate(members_):
  if time.monotonic()-tick>=freeze['worker_charged_budget_seconds']-240:
   draft=members_[index:];break
  start=time.monotonic();family,mask=m['family'],m['mask'];prefix_control=partial(family,mask,eye[0][:9]);assert prefix_control['status']=='SAT','FAILED_CONTROL_ADMITTED_PREFIX_LOST';call,sol=batch(family,mask,eye,f'EYE_{m["id"]}');proof=None;corepin=None
  for s in sol:assert literal(family,mask,s['key'],s['plaintext'])==eye
  verdict='UNKNOWN' if call['status']!='COMPLETE' else 'OPEN' if sol else 'EMPTY_PENDING_CORE'
  if verdict=='EMPTY_PENDING_CORE':
   proof=minimal(family,mask,eye[0],cap=freeze['caps']['partial_seconds'])
   if proof['status']=='UNSAT' and proof.get('deletion_minimal'):
    cp=G/f'cores/{m["id"]}.json';write(cp,proof);corepin=pin(cp);verdict='DEAD'
   else:verdict='UNKNOWN_EMPTY_PENDING_CORE'
  controls=[]
  for i,ct in enumerate(nulls):
   nc,ns=batch(family,mask,ct,f'EYE_NULL_{i}_{m["id"]}');same=proof is not None and proof.get('status')=='UNSAT' and all(ct[f['body']][f['clock']]==f['glyph'] for f in proof['core'])
   if same:assert nc['status']=='COMPLETE' and not ns,'FAILED_CONTROL_SAME_CERTIFIED_CORE_NULL_OPEN'
   for s in ns:assert literal(family,mask,s['key'],s['plaintext'])==ct
   controls.append(dict(case=i,verdict='UNKNOWN' if nc['status']!='COMPLETE' else 'OPEN' if ns else 'DEAD',call=nc,same_certified_core=bool(same),independent_calibration=False))
  row=dict(member=m,verdict=verdict,Eye=call,core=corepin,core_cells=None if proof is None else len(proof.get('core',[])),core_status=None if proof is None else proof['status'],nulls=controls,seconds=time.monotonic()-start,plaintext_selected=False,owner_gate_required=verdict=='OPEN')
  with op.open('a') as fh:fh.write(json.dumps(row,sort_keys=True)+'\n')
  done.append(row['verdict'])
  if (index+1)%64==0:print('EYE_PART',part,index+1,len(members_),dict(collections.Counter(done)),round(time.monotonic()-tick,3),flush=True)
 write(G/f'eye_part_{part}_unrun.json',draft);write(R/f'EYE_PART_{part}_1135.json',dict(status='COMPLETE' if not draft else 'BUDGET_REMAINDER',expected=len(members_),done=len(done),counts=dict(collections.Counter(done)),seconds=time.monotonic()-tick,results=pin(op),unrun=pin(G/f'eye_part_{part}_unrun.json')))
 clock('eye_worker_complete',part=part,done=len(done),counts=dict(collections.Counter(done)),concurrent_numerical_workers=2)

def close():
 clock('stage3_eye_join_before');freeze=read(R/'FREEZE1135.json');parts=[read(R/f'EYE_PART_{i}_1135.json') for i in range(2)];counts=collections.Counter();nulls=collections.Counter();same=0;opens=[];unknown=[];cert_sizes=collections.Counter();allids=set();draft=[]
 for part in range(2):
  with (G/f'eye_part_{part}_results.jsonl').open() as fh:
   for line in fh:
    r=json.loads(line);mid=r['member']['id'];assert mid not in allids;allids.add(mid);counts[r['verdict']]+=1
    if r['verdict']=='OPEN':opens.append(r['member'])
    if r['verdict'].startswith('UNKNOWN'):unknown.append(r['member'])
    if r['core_cells'] is not None:cert_sizes[r['core_cells']]+=1
    for n in r['nulls']:nulls[n['verdict']]+=1;same+=n['same_certified_core']
  draft.extend(read(G/f'eye_part_{part}_unrun.json'))
 assert len(allids)+len(draft)==freeze['selected'];charged=sum(p['seconds'] for p in parts)
 if draft or unknown:
  write(R/'REQUEST_DRAFT_1135_READY.json',dict(status='READY_NOT_SUBMITTED',reason='Frozen compute or certificate budget remainder; no negative coverage for these rows',unrun=draft,uncertified=unknown,forecast_seconds_per_design=read(R/'PRICE1135.json')['conservative_seconds_per_design']))
 write(R/'EYE_CENSUS1135.json',dict(status='COMPLETE' if not draft and not unknown else 'BUDGET_OR_CERTIFICATE_REMAINDER',designs=len(allids),counts=dict(counts),null_counts=dict(nulls),same_core_null_calls=same,core_size_histogram=dict(cert_sizes),open_members=opens,unknown_members=unknown,remainder=len(draft)+freeze['remainder'],parts=parts,charged_compute_seconds=charged,ceiling_seconds=3600,raw_imports=1,plaintext_selected=False,owner_gate_runs=0,scope='Exact normalized rules,6806affine namings,933framing only. EveryDEADhas an independent physical deletion-minimal core. Same-core null deaths are not independent calibration. No general deck-family exclusion.'))
 clock('stage3_complete',counts=dict(counts),charged_compute_seconds=charged);checkpoint('stage3 complete every scheduled affine-naming Eye and strict-null census with physical cores')
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 elif sys.argv[1]=='worker':worker(sys.argv[2])
 elif sys.argv[1]=='close':close()
