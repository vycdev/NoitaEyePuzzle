"""Sealed two-worker ladder with prospective seeds and per-call caps."""
from wd1121_sources import *
from concurrent.futures import ThreadPoolExecutor
PILOT_CAP=30
KEY_CAP=2**20
RUNG_COUNTS=[16,128,1024,8192,65536]
def label(row):return f'{row["family"]}_{row["model"]}_{row["count"]}'
def make_case(pair,rung,i,book,phase='pilot',pindex=0):
 m=pair['model'];fam=pair['family'];count=rung['count'];r=pair['pair_index']*5+rung['index'];base=1121200000 if phase=='pilot' else 1121400000;nb=1121250000 if phase=='pilot' else 1121450000
 seed=base+100*(r if phase=='pilot' else pindex)+i;ns=nb+100*(r if phase=='pilot' else pindex)+i;rng=random.Random(seed);h=rng.randrange(count);q=rng.randrange(83);sig=list(range(83));random.Random(seed+3000).shuffle(sig);D=catalogue(m,fam)[h]
 row=dict(model=m,family=fam,pair_index=pair['pair_index'],r=r,rung_index=rung['index'],count=count,bits=math.log2(count),i=i,seed=seed,nullseed=ns,book=book['book'],phase=phase)
 tag=label(row)+f'_{phase}_{i}';inp=G/f'inputs/{tag}_plant.json';ans=G/f'answers/{tag}.json';nul=G/f'inputs/{tag}_null.json';cp=R/f'NULLCERT_{tag}_1121.json'
 try:
  pt,prov=source_join_d(m,q,seed,(ROOT/book['normalized']['path']).read_text(),D);ct=encode_d(m,q,pt,sig,D)
  write(ans,dict(model=m,family=fam,count=count,seed=seed,hidden=h,D=D,q=q,naming=sig,plaintext=pt,provenance=prov))
  try:child,cert=strict_null(ct,ns)
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=ns,error=str(e),no_redraw=True)
  write(inp,dict(ciphertext=ct,status='BUILT'));write(nul,dict(ciphertext=child,status=cert.get('status','CERTIFIED')));row['structure']=structural(ct)
 except RuntimeError as e:
  ct=None;cert=dict(status='SOURCE_BUILDER_ATTEMPT_CAP',seed=seed,error=str(e),no_redraw=True);write(inp,dict(ciphertext=None,status=cert['status']));write(nul,dict(ciphertext=None,status=cert['status']));write(ans,dict(status=cert['status']))
 write(cp,cert);row.update(plant=pin(inp),answer=pin(ans),null=pin(nul),null_certificate=pin(cp));return row

def setup():
 clock('stage3_setup_before');assert read(R/'CONTROLS1121.json')['status']=='PASS';esc=read(R/'ESCAPE1121.json');pairs=[]
 for p in esc['advancing']:
  pairs.append(dict(p,pair_index=len(pairs),rungs=rungs(p['model'],p['family'])))
 fresh_sources('pilot')
 write(R/'LADDER1121.json',dict(status='FROZEN_BEFORE_PILOT_CALLS',pairs=pairs,call_cap_seconds=PILOT_CAP,key_cap=KEY_CAP,workers=2,r_formula='r=5*pair_index+rung_index; pair_index and rung_index below fixed before draws. plantseed=1121200000+100*r+case;nullseed=1121250000+100*r+case.',hidden_law='One uniform parameter in the nested candidate prefix, then one uniform reset; independent seeded arbitrary glyph naming. No redraw from recovery outcomes.',POWERED='Both complete plants retain exact true(h,q,sigma), select>=98%, independently reencrypt selected and planted texts exactly; both strictnulls COMPLETE and empty or noA27v3readable candidate among their entire legalkeysets. Infeasible/capped nulls fail. Stop a pair after its firstunpoweredrung.',separation='Same-executor procedural generation, input-only solver calls, pushedoutputseals before answer grading; not independent-human orOS-enforcedblindness.',source_builder='Pinned1054/1076; verbatim windows/realcopies/artificialjoins/twomaskconditioned5characterbridges, source-law failure is retained, no redraw.',Eye_reads=0))
 checkpoint('stage3 freeze nested ladder budgets seeds and source books')
def prepare_round(j):
 clock('stage3_round_prepare_before',round=j);lad=read(R/'LADDER1121.json');books=read(R/'PILOT_SOURCES1121.json')['books'];pairs=lad['pairs']
 if j:
  prior=read(R/f'POWER_ROUND{j-1}_1121.json');good={(x['model'],x['family']) for x in prior['pairs'] if x['POWERED']};pairs=[p for p in pairs if (p['model'],p['family']) in good]
 cases=[]
 for pair in pairs:
  if j>=len(pair['rungs']):continue
  for i,b in enumerate(books):cases.append(make_case(pair,pair['rungs'][j],i,b))
 write(R/f'PILOT_ROUND{j}_1121.json',dict(status='SEALED_BEFORE_CALLS',round=j,cases=cases,cap=PILOT_CAP,key_cap=KEY_CAP,workers=2));clock('stage3_round_inputs_sealed',round=j,plants=len(cases),nulls=len(cases));checkpoint(f'stage3 round{j} seal pilot inputs before census calls');return cases

def one_call(task):
 row,kind=task;inp=read(ROOT/row[kind]['path']);ct=inp['ciphertext'];tag=label(row)+f'_pilot_{kind}{row["i"]}'
 if ct is None:
  op=G/f'outputs/{tag}.json';write(op,dict(status=inp['status'],accepted_keys=None,selected=None));call=dict(model=row['model'],family=row['family'],label=tag,status=inp['status'],accepted_keys=None,seconds=0,output=pin(op))
 else:_,call=solve_wide(row['model'],row['family'],row['count'],ct,tag,cap=PILOT_CAP,score=True)
 return dict(model=row['model'],family=row['family'],count=row['count'],i=row['i'],kind=kind,call=call)
def run_round(j):
 clock('stage3_round_calls_before',round=j);path=R/f'PILOT_ROUND{j}_1121.json';pushed(path);cases=read(path)['cases'];tasks=[(r,k) for r in cases for k in ['plant','null']]
 calls=[]
 with ThreadPoolExecutor(max_workers=2) as pool:
  for result in pool.map(one_call,tasks):
   calls.append(result);write(G/f'outputs/round{j}_partial_calls.json',calls)
 write(R/f'OUTPUT_SEAL_ROUND{j}_1121.json',dict(status='ALL_OUTPUTS_SEALED_BEFORE_GRADING',round=j,calls=calls));clock('stage3_round_outputs_sealed',round=j,calls=len(calls));checkpoint(f'stage3 round{j} seal every pilot output before answer reveal')
def grade_case(row,pc,nc):
 ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];obj=read(ROOT/pc['output']['path']);null=read(ROOT/nc['output']['path']);w=obj.get('selected');truth=False;retained=False;re=False;correct=0;res=[]
 if ct is not None:
  D=ans['D'];truth=physical_literal_d(row['model'],ans['q'],ans['plaintext'],ans['naming'],D)==ct;assert truth
  if pc.get('all_keys'):
   with (ROOT/pc['all_keys']['path']).open() as f:
    for line in f:
     z=json.loads(line)
     if z['hidden']==ans['hidden'] and z['key']==ans['q'] and z['naming']==ans['naming'] and z['text']==ans['plaintext']:retained=True
 if w:
  correct=sum(a==b for a,b in zip(sum(ans['plaintext'],[]),sum(w['text'],[])));legal=sorted(w['naming'])==list(range(83)) and 0<=w['key']<83 and 0<=w['hidden']<row['count'] and w['D']==list(catalogue(row['model'],row['family'])[w['hidden']]);re=legal and physical_literal_d(row['model'],w['key'],w['text'],w['naming'],w['D'])==ct;assert re
  res=[(b,t) for b,(a,c) in enumerate(zip(ans['plaintext'],w['text'])) for t,(x,y) in enumerate(zip(a,c)) if x!=y]
  vf=features(w['text']);vi=independent_features(w['text']);assert all(abs(vf[k]-vi[k])<1e-7 for k in vf)
 else:vf=None
 nread=False;readablekeys=0
 if null['status']=='COMPLETE' and nc.get('all_keys'):
  seen={}
  with (ROOT/nc['all_keys']['path']).open() as f:
   for line in f:
    z=json.loads(line);flat=tuple(sum(z['text'],[]))
    if flat not in seen:seen[flat]=features(z['text'])['accepted_v3']
    readablekeys+=seen[flat]
  nread=readablekeys>0
 nullok=null['status']=='COMPLETE' and not nread
 success=obj['status']=='COMPLETE' and retained and correct>=math.ceil(.98*sum(L)) and re and truth
 return dict(model=row['model'],family=row['family'],count=row['count'],bits=row['bits'],i=row['i'],book=row['book'],plant_keys=obj['accepted_keys'],plant_status=obj['status'],completed_hidden=obj.get('completed_hidden'),total_hidden=row['count'],seconds=pc['seconds'],true_key_retained=retained,correct=correct,total=sum(L),selected_reencrypts=re,residuals_certified=re and truth,residual_coordinates=res,A27_v3=vf,plant_success=success,null_keys=null['accepted_keys'],null_status=null['status'],null_readable=nread,null_readable_keys=readablekeys,null_ok=nullok,null_seconds=nc['seconds'])
def grade_round(j):
 clock('stage3_round_grade_before',round=j);sp=R/f'OUTPUT_SEAL_ROUND{j}_1121.json';pushed(sp);cases=read(R/f'PILOT_ROUND{j}_1121.json')['cases'];calls=read(sp)['calls'];rows=[];pairs=[]
 for row in cases:
  cc=[c for c in calls if (c['model'],c['family'],c['i'])==(row['model'],row['family'],row['i'])];pc=next(c['call'] for c in cc if c['kind']=='plant');nc=next(c['call'] for c in cc if c['kind']=='null');rows.append(grade_case(row,pc,nc))
 for row in cases[::2]:
  rr=[r for r in rows if (r['model'],r['family'])==(row['model'],row['family'])];powered=len(rr)==2 and all(r['plant_success'] and r['null_ok'] for r in rr)
  pairs.append(dict(model=row['model'],family=row['family'],pair_index=row['pair_index'],rung_index=j,count=row['count'],bits=row['bits'],POWERED=powered,plant_keys=[r['plant_keys'] for r in rr],correct=[r['correct'] for r in rr],seconds=[r['seconds'] for r in rr],null_keys=[r['null_keys'] for r in rr],null_status=[r['null_status'] for r in rr],null_seconds=[r['null_seconds'] for r in rr],plant_status=[r['plant_status'] for r in rr],true_key_retained=[r['true_key_retained'] for r in rr],reason='POWERED' if powered else 'First unpowered rung: completion, retention,98%equivalence or strictnull requirement failed.'))
 write(R/f'POWER_ROUND{j}_1121.json',dict(status='COMPLETE',round=j,pairs=pairs,rows=rows,owner_gate_credit=0));clock('stage3_round_complete',round=j,powered=sum(r['POWERED'] for r in pairs),pairs=len(pairs));checkpoint(f'stage3 round{j} grade powered rungs and first walls');return pairs

def finish():
 clock('stage3_pricing_before');lad=read(R/'LADDER1121.json');allrows=[]
 for j in range(5):
  p=R/f'POWER_ROUND{j}_1121.json'
  if p.exists():allrows+=read(p)['pairs']
 widest=[];walls=[]
 for p in lad['pairs']:
  rr=[x for x in allrows if (x['model'],x['family'])==(p['model'],p['family'])];good=[x for x in rr if x['POWERED']]
  widest.append(dict(model=p['model'],family=p['family'],pair_index=p['pair_index'],widest=max(good,key=lambda x:x['count']) if good else None,first_unpowered=next((x for x in rr if not x['POWERED']),None)))
 # Each chosen pair owns five30secondcalls; two workers have2100seconds.
 # This cap is identical in the subsequent gate and frozen Eye decode.
 good=[dict(x['widest'],pair_index=x['pair_index']) for x in widest if x['widest']]
 good.sort(key=lambda x:(max(x['seconds']+x['null_seconds']),x['count'],x['family'],x['model']))
 maxpairs=2*(2100-60)//(5*(PILOT_CAP+5));chosen=good[:maxpairs];deferred=good[maxpairs:];price=math.ceil(5*len(chosen)/2)*(PILOT_CAP+5)+60 if chosen else 0
 write(R/'POWER1121.json',dict(status='COMPLETE',widest=widest,chosen=chosen,deferred=deferred,POWERED=len(good),PRICED=price<=2100,conservative_two_worker_price_seconds=price,per_call_cap=PILOT_CAP,external_slot_seconds=PILOT_CAP+5,serial_reserve_seconds=60,Eye_parent_nulls_per_pair=4,workers=2,budget_seconds=2100,owner_gate_credit=0,Eye_reads=0,verdict='POWERED_PRICED' if chosen else 'WIDEN_WALL'))
 if deferred:
  write(R/'REQUEST_DRAFT_1121_READY.json',dict(status='DRAFT_NOT_SUBMITTED',pairs=deferred,conservative_two_worker_seconds=math.ceil(5*len(deferred)/2)*PILOT_CAP,fits40hours=math.ceil(5*len(deferred)/2)*PILOT_CAP<=144000,no_queue_mutation=True,no_Eye_inputs_attached=True))
 clock('stage3_complete',powered=len(good),chosen=len(chosen),deferred=len(deferred),price_seconds=price);checkpoint('stage3 widest powered rungs walls and two-worker Eye pricing')

def main():
 setup()
 for j in range(5):
  cases=prepare_round(j)
  if not cases:break
  run_round(j);pairs=grade_round(j)
  if not any(p['POWERED'] for p in pairs):break
 finish()
if __name__=='__main__':
 if len(sys.argv)>1:globals()[sys.argv[1]](*([int(sys.argv[2])] if len(sys.argv)>2 else []))
 else:main()
