"""Single-use gated public-puzzle census, nulls first and no copy premises."""
from m84_1073_solver import *
from m84_1073_nulls import make_null,independent_detect
def prepare():
 clock('stage2_eye_freeze_before');g=read(R/'GATE1073.json');models=[m for m in MODELS if any(x['model']==m and x['passed']for x in g['models'])];assert models
 f=read(R/'GATE_FREEZE1073.json');prices=read(R/'CONTROLS1073.json')['models']
 estimates=[dict(model=m,domain=domain(m),primary_5packet_seconds=5*next(x for x in prices if x['model']==m)['full_price']['wall_seconds'],with_independent_5packet_conservative_seconds=next(x for x in prices if x['model']==m)['conservative_5packet_seconds'])for m in models]
 assert clock('stage2_eye_price_checkpoint')+sum(e['with_independent_5packet_conservative_seconds']for e in estimates)+300<10200
 write(R/'EYE_FREEZE1073.json',dict(models=models,gate=pin(R/'GATE1073.json'),gate_freeze=pin(R/'GATE_FREEZE1073.json'),proposal=pin(R/'PROPOSALS1073.json'),primary=pin(G/'engine'),independent=pin(G/'independent'),model=f['model'],solver=f['solver'],null=pin(ROOT/'scripts/m84_1073_nulls.py'),null_sources=[pin(ROOT/'scripts'/s)for s in ['m81_1054_nulls.py','cl1030_null_kernel.cpp','cl1030_null_detect.cpp','rt1065_native.cpp','rt1065_screen.py']],scorer=pin(R/'SCORER1073.json'),packet_sha256=PACKET_SHA,raw_sha256=RAW_SHA,framing='933 c1-onward nine bodies; numeric labels0..82; independent resets; no free naming.',cap_seconds=120,prices=estimates,null_seeds='1073900000+100*rank+i',null_law='Exact perbody histogram,36opening forks,mask49,lengths,no doubles and every18detected isomorph interval. Fixed first49 in E1/W1; feasibility-conditioned local histogram permutations, no mixing claim.',null_threshold='More than1/4 raw legal null emissions =>NULL_LOOSE,Eye census report-only.',census='One production whole-domain run/model; independent forward-chart verification in the same frozen run. No score or passages prune. Any returned key receipt is pushed before explicit independent all-nine decode and frozen score.',request_draft='Not needed: full serial domains priced below budget.',runs=1))
 clock('stage2_eye_frozen',models=models);checkpoint('freeze single-use Eye censuses after passed owner gates')
def nulls():
 clock('stage2_eye_nulls_before');f=read(R/'EYE_FREEZE1073.json');pushed(R/'EYE_FREEZE1073.json');pushed(R/'GATE1073.json');assert not(R/'EYE_ACCESS1073.json').exists()
 write(R/'EYE_ACCESS1073.json',dict(status='PARENT_NULL_PREPARATION',raw_reads=1,utc=dt.datetime.now(dt.timezone.utc).isoformat(),parent_census_calls=0))
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW_SHA
 data=json.loads(raw)['messages'];ct=[data[n]['values'][1:]for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
 ip=G/'inputs/EYE_INPUT.json';write(ip,dict(ciphertext=ct));assert sha(ip)==PACKET_SHA
 facts=structural(ct);assert facts['lengths']and facts['forks']==36 and facts['mask49']and facts['labels']==83 and facts['doubles']==0
 # Execute the exact safe adapter in an owned namespace; no predicate invoked.
 ns=dict(globals());adapter=ROOT.with_name('NoitaEyePuzzle-lane2')/'scripts/rt1065_safe_screen.py';defs(adapter,{'safe_screen'},ns);screen=ns['safe_screen'](ct);assert not screen['machine_excluded']and screen['status']=='CONDITIONAL_ONLY'
 hits=independent_detect(ct);assert len(hits)==18
 write(R/'OBSERVATIONS_RECOMPUTED1073.json',dict(packet=pin(ip),facts=facts,tree=[(i,j,lcp(ct[i],ct[j]))for i,j,k in TREE],mask49=''.join('='if a==b else'!'for a,b in zip(ct[0][:49],ct[1][:49])),safe_screen=screen,solver_consumes_passages=False,previous_stage0_pins=pin(R/'PINS1073.json')))
 rows=[]
 for model in f['models']:
  m=MODELS.index(model)
  for i in range(4):
   clock('stage2_eye_null_checkpoint',model=model,case=i)
   child,cert=make_null(ct,1073900000+100*m+i);assert cert['original_windows']==18 and cert['all_original_isomorphs_preserved']
   ni=G/f'inputs/eye_{model}_null_{i}.json';write(ni,dict(ciphertext=child));cp=R/f'NULL_CERT1073_{model}_{i}.json';write(cp,cert)
   out,c=solve(model,child,f'eye_{model}_null_{i}');ind,ic=solve(model,child,f'eye_{model}_null_{i}_ind',independent=True);assert out['keys']==ind['keys']
   rows.append(dict(model=model,case=i,seed=1073900000+100*m+i,packet=pin(ni),certificate=pin(cp),primary=c,independent=ic,keys=len(out['keys'])))
 write(R/'NULLS1073.json',dict(rows=rows,all_outputs_sealed_before_parent=True,models=[dict(model=m,emitting_nulls=sum(r['keys']>0 for r in rows if r['model']==m),legal_keys=sum(r['keys']for r in rows if r['model']==m),NULL_LOOSE=sum(r['keys']>0 for r in rows if r['model']==m)>1)for m in f['models']],packet=pin(ip)))
 clock('stage2_eye_nulls_sealed',emissions=sum(r['keys']>0 for r in rows));checkpoint('seal and push four histogram-matched null outputs per recipe before Eyes')
def census():
 clock('stage2_eye_census_before');f=read(R/'EYE_FREEZE1073.json');pushed(R/'NULLS1073.json');pushed(R/'EYE_FREEZE1073.json');assert sha(G/'engine')==f['primary']['sha256']and sha(G/'independent')==f['independent']['sha256']
 null=read(R/'NULLS1073.json');ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];assert not(R/'EYE_KEY_SEAL1073.json').exists();rows=[]
 for model in f['models']:
  clock('stage2_eye_model_before',model=model);out,c=solve(model,ct,f'eye_{model}_parent');ind,ic=solve(model,ct,f'eye_{model}_parent_ind',independent=True);assert out['keys']==ind['keys']
  rows.append(dict(model=model,domain=domain(model),keys=out['keys'],primary=c,independent=ic,null_summary=next(x for x in null['models']if x['model']==model)))
 write(R/'EYE_KEY_SEAL1073.json',dict(rows=rows,keys_sealed_before_explicit_independent_decode=True,readability_not_called=True))
 x=read(R/'EYE_ACCESS1073.json');x.update(status='CENSUS_COMPLETE_KEYS_SEALED',parent_census_calls=len(rows),end_utc=dt.datetime.now(dt.timezone.utc).isoformat());write(R/'EYE_ACCESS1073.json',x)
 clock('stage2_eye_keys_sealed',legal_keys=sum(len(r['keys'])for r in rows));checkpoint('seal exact Eye key sets before independent text export and readability')
def decode():
 clock('stage3_independent_decode_before');pushed(R/'EYE_KEY_SEAL1073.json');rows=read(R/'EYE_KEY_SEAL1073.json')['rows'];ct=read(G/'inputs/EYE_INPUT.json')['ciphertext']
 from m84_1073_readability import features,independent_features
 results=[]
 for r in rows:
  witnesses=[]
  for key in r['keys']:
   pt=literal_decode(r['model'],key,ct);assert pt is not None and physical(r['model'],key,pt)==ct;card=features(pt);ind=independent_features(pt)
   for k in card:
    if isinstance(card[k],bool):assert card[k]==ind[k]
    else:assert abs(card[k]-ind[k])<1e-7
   witnesses.append(dict(key=key,plaintext=[''.join(ABC[a]for a in b)for b in pt],reencrypted_characters=sum(L),card=card))
  readable=sum(w['card']['accepted_v3']for w in witnesses);status='NULL_LOOSE'if r['null_summary']['NULL_LOOSE']else'LEGAL_KEY'if witnesses else'EYE_EMPTY'
  result=dict(model=r['model'],status=status,domain=r['domain'],interval=[0,r['domain']],canonical_order='u,v,q lexicographic',legal_keys=len(witnesses),readable=readable,witnesses=witnesses,primary=r['primary'],independent=r['independent'],nulls=r['null_summary'],single_actual_census=True,scope='This complete finite numeric chart only. Copy-relabelling screen never excludes. Eye0/null0 supplies no contrast or cipher SIGNAL.')
  write(R/f'EYE1073_{r["model"]}.json',result);results.append(result)
  if readable:
   (ROOT/'notes/pending/ALERT_DRAFT_1073.md').write_text('LOCAL DRAFT ONLY. Frozen finite recipe '+r['model']+' emits '+str(readable)+' A27v3-admitted text(s). Exact text and replay certificates are in EYE1073; inspect semantic readability before any solve claim. No external post.\n')
 write(R/'EYE1073.json',dict(models=results,legal_keys=sum(r['legal_keys']for r in results),readable=sum(r['readable']for r in results),request_draft=None))
 clock('stage3_complete',legal_keys=sum(r['legal_keys']for r in results),readable=sum(r['readable']for r in results));checkpoint('independent all-body replay and frozen score report complete')
if __name__=='__main__':globals()[sys.argv[1]]()
