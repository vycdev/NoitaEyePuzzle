"""Fresh, sealed whole-ciphertext power and price pilot."""
from m92_1120_sources import *
from m92_1120_stage3 import active
from m92_1120_solver import pushed

def supplemental_freshness():
 from m92_1120_stage0 import allowed
 rel='results/kshare_1116_20261106/RESERVATIONS1116.json';assert allowed(rel),'FAIL_CLOSED_BEFORE_CONTENT'
 data=subprocess.check_output(['git','show','HEAD:'+rel]);x=json.loads(data);inv=read(G/'freshness_inventory.json');old=set(inv['ids']);more=set()
 def walk(x,key=''):
  if isinstance(x,dict):
   for k,v in x.items():walk(v,k.lower())
  elif isinstance(x,list):
   if any(z in key for z in ['book','reserved','used_ids','source_ids']):more.update(int(v) for v in x if isinstance(v,(int,str)) and str(v).isdigit())
   for v in x:walk(v,key)
  elif isinstance(x,int) and key in ['book','book_id','bid','gutenberg_id','pg_id']:more.add(x)
 walk(x);inv['ids']=sorted(old|more);write(G/'freshness_inventory.json',inv)
 res=read(R/'RESERVATIONS1120.json');res['reserved_ids']=[v for v in res['reserved_ids'] if v not in more];assert len(res['reserved_ids'])>=160;write(R/'RESERVATIONS1120.json',res)
 write(R/'SOURCE_AUDIT_SUPPLEMENT1120.json',dict(before_prose_content=True,path=rel,sha256=hashlib.sha256(data).hexdigest(),allowlist_asserted=True,additional_reserved_or_used_ids=sorted(more-old),remaining_reserved=len(res['reserved_ids']),scope='Exact completed1116reservation descriptor discovered from the shared ledger/map. Running1118/1119remain excluded. Other missing/protected steps retain the Stage0conditional qualification.'))
 write(R/'INPUT_SCOPE1120.json',dict(status='EXACT_PATH_ADMINISTRATIVE_ORDER_EXCEPTION',detail='During inspection, one allowed exact-path completed1116reservation descriptor was read manually before the automated supplemental allowlist assertion. The later asserted audit confirms it was allowed but does not erase the ordering exception. No protected content, packet or prose was accessed by that read.',effect='No clean procedural input-scope qualification claimed. Reserved prose IDs are filtered before any prose content or plant construction; science and frozen seeds are unchanged.'))
def fresh_sources(phase='pilot'):
 dest=R/f'{phase.upper()}_SOURCES1120.json'
 if dest.exists():return read(dest)['books']
 res=read(R/'RESERVATIONS1120.json');inv=read(G/'freshness_inventory.json');old=set(inv['hashes']);used=set(inv['ids'])|set(res['used_ids']);chosen=[];rejected=[]
 lo,hi,wanted=(0,80,2) if phase=='pilot' else (80,160,4)
 for bid in res['reserved_ids'][lo:hi]:
  clock('source_preflight',phase=phase,book=bid);assert bid not in used
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Previously used source hash';chosen.append(b);print('SOURCE',bid,b['title'].replace('\n',' '),flush=True)
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
  write(dest,dict(status='SOURCE_PREFLIGHT',books=chosen,used_ids=[b['book'] for b in chosen],rejected=rejected,candidate_slice=[lo,hi],rule='First eligible English prose sources under fixed size/format/hash preflight. No outcome-conditioned redraw.'))
  if len(chosen)==wanted:break
 assert len(chosen)==wanted,'Reserved public source slice exhausted'
 res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in chosen});write(R/'RESERVATIONS1120.json',res);return chosen

def make_case(m,d,i,b,phase):
 base=1120200000 if phase=='pilot' else 1120400000;nb=1120250000 if phase=='pilot' else 1120450000;seed=base+100*d+i;ns=nb+100*d+i;q=random.Random(seed).randrange(83);sig=list(range(83));random.Random(seed+3000).shuffle(sig)
 pt,prov,copies=source_join(m,q,seed,(ROOT/b['normalized']['path']).read_text());ct=encode(m,q,pt,sig)
 try:child,cert=strict_null(ct,ns)
 except ValueError as e:child=None;cert=json.loads(str(e))
 except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=ns,error=str(e),no_redraw=True)
 ip=G/f'inputs/{m}_{phase}_plant{i}.json';ap=G/f'answers/{m}_{phase}_{i}.json';np_=G/f'inputs/{m}_{phase}_null{i}.json';cp=R/f'NULLCERT_{m}_{phase}_{i}_1120.json'
 write(ip,dict(ciphertext=ct));write(ap,dict(model=m,seed=seed,q=q,naming=sig,plaintext=pt,provenance=prov,book=b['book']));write(np_,dict(ciphertext=child,status=cert.get('status','CERTIFIED')));write(cp,cert)
 return dict(model=m,d=d,i=i,seed=seed,nullseed=ns,book=b['book'],plant=pin(ip),answer=pin(ap),null=pin(np_),null_certificate=pin(cp),structure=structural(ct))
def prepare():
 clock('stage4_prepare_before');assert read(R/'CONTROLS1120.json')['status']=='PASS';supplemental_freshness();books=fresh_sources();models=active();cases=[make_case(m,d,i,b,'pilot') for d,m in enumerate(models) for i,b in enumerate(books)]
 write(R/'PILOT1120.json',dict(status='SEALED_BEFORE_CALLS',models=models,design_indices={m:d for d,m in enumerate(models)},cases=cases,cap_seconds=30,key_cap=2**20,solver=pin('scripts/m92_1120_census.cpp'),models_pin=pin('scripts/m92_1120_models.py'),binary=pin(G/'census'),selection='Pinned SELECTOR1076 only over complete full-key sets; A27v3reportonly.',POWERED='Both plants complete, retain true full key and select>=98%characters with independent exact re-encryption/equivalence; both unchanged strictnulls complete empty or selected unreadable. Infeasible/capped nulls fail without redraw.',PRICED='Every POWERED design has five40second native census calls with5second outer allowance: maximum6*5*45=1350seconds<1800seconds at one worker. Pilot itself retains30seconds/call.',owner_gate='A new design-hidden4plant/4strictnull owner gate is required after EyeOPEN; no pilot credit.'))
 clock('stage4_inputs_sealed',plants=len(cases),nulls=len(cases));checkpoint('stage4 seal fresh prose power pilot inputs before calls')
def run():
 clock('stage4_calls_before');pushed(R/'PILOT1120.json');calls=[]
 for row in read(R/'PILOT1120.json')['cases']:
  for kind in ['plant','null']:
   x=read(ROOT/row[kind]['path']);label=f'{row["model"]}_pilot_{kind}{row["i"]}'
   if x['ciphertext'] is None:
    op=G/f'outputs/{label}.json';write(op,dict(status=x['status'],accepted_keys=None,selected=None,witnesses=[]));call=dict(model=row['model'],label=label,status=x['status'],accepted_keys=None,seconds=0,output=pin(op))
   else:o,call=solve(row['model'],x['ciphertext'],label,cap=30,score=True)
   calls.append(dict(model=row['model'],i=row['i'],kind=kind,call=call))
  clock('stage4_case_outputs_sealed',model=row['model'],case=row['i'])
 write(R/'OUTPUT_SEAL1120.json',dict(calls=calls,all_outputs_before_answers=True,separation='Same-executor procedural separation; solver calls consume inputs only. No OS-enforced or human-independent blindness claimed.'))
 checkpoint('stage4 seal all pilot selections before opening answers')
def grade_case(row,pc,nc):
 ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];o=read(ROOT/pc['output']['path']);no=read(ROOT/nc['output']['path']);w=o.get('selected');true=False
 assert physical_literal(row['model'],ans['q'],ans['plaintext'],ans['naming'])==ct
 if pc.get('all_keys'):
  with (ROOT/pc['all_keys']['path']).open() as f:
   for line in f:
    z=json.loads(line);true|=z['key']==ans['q'] and z['naming']==ans['naming'] and z['text']==ans['plaintext']
 correct=sum(a==b for a,b in zip(sum(ans['plaintext'],[]),sum(w['text'],[]))) if w else 0
 re=bool(w) and physical_literal(row['model'],w['key'],w['text'],w['naming'])==ct
 if w:
  assert abs(score_text(w['text'])-o['best_score'])<1e-7
  v=features(w['text']);vi=independent_features(w['text']);assert all(abs(v[k]-vi[k])<1e-7 for k in v)
 else:v=None
 nr=bool(no.get('selected')) and bool(features(no['selected']['text'])['accepted_v3']);nok=no['status']=='COMPLETE' and (no['accepted_keys']==0 or not nr)
 good=o['status']=='COMPLETE' and true and correct>=math.ceil(.98*sum(L)) and re
 return dict(model=row['model'],case=row['i'],plant_keys=o['accepted_keys'],plant_status=o['status'],true_key_retained=true,correct=correct,total=sum(L),selected_reencrypts=re,residuals_certified=bool(re),residual_coordinates=[(b,t) for b,(aa,bb) in enumerate(zip(ans['plaintext'],w['text'])) for t,(a,c) in enumerate(zip(aa,bb)) if a!=c] if w else [],A27_v3=v,plant_success=good,seconds=pc['seconds'],null_keys=no['accepted_keys'],null_status=no['status'],null_readable=nr,null_ok=nok,null_seconds=nc['seconds'])
def grade():
 clock('stage4_grade_before');pushed(R/'OUTPUT_SEAL1120.json');p=read(R/'PILOT1120.json');calls=read(R/'OUTPUT_SEAL1120.json')['calls'];rows=[];summary=[]
 for r in p['cases']:
  pc=next(x['call'] for x in calls if x['model']==r['model'] and x['i']==r['i'] and x['kind']=='plant');nc=next(x['call'] for x in calls if x['model']==r['model'] and x['i']==r['i'] and x['kind']=='null');rows.append(grade_case(r,pc,nc))
 for m in p['models']:
  rr=[x for x in rows if x['model']==m];power=len(rr)==2 and all(x['plant_success'] and x['null_ok'] for x in rr)
  summary.append(dict(model=m,POWERED=power,verdict='POWERED' if power else 'UNPOWERED',plant_keys=[x['plant_keys'] for x in rr],correct=[x['correct'] for x in rr],null_keys=[x['null_keys'] for x in rr],null_status=[x['null_status'] for x in rr],anatomy=[{k:x[k] for k in ['case','plant_status','true_key_retained','plant_success','null_ok','null_status']} for x in rr]))
 powered=[r['model'] for r in summary if r['POWERED']];price=len(powered)*5*45
 write(R/'POWER1120.json',dict(models=summary,rows=rows,POWERED=powered,PRICED=price<=1800,conservative_price_seconds=price,per_call_cap=40,external_call_timeout=45,Eye_parent_nulls=4,Eye_reads=0,owner_gate_credit=0))
 clock('stage4_complete',POWERED=powered,PRICED=price<=1800,price=price);checkpoint('stage4 grade powered designs and frozen one-worker price')
if __name__=='__main__':globals()[sys.argv[1]]()
