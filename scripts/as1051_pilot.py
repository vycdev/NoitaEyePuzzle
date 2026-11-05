"""Freeze, generate, seal all18streams, then grade the A4 short-crib pilot."""
from as1051_run import *
def source_context():
 ns=dict(globals());definitions(ROOT/'scripts/gp1040_plants.py',{'pool','groups','branches','triple_options','choose_text'},ns);return ns
def null_context():
 ns=dict(globals(),SHAPE=OPEN)
 definitions(ROOT/'scripts/rt1023_nulls.py',{'Hit','arr','pattern'},ns);ns['ctx']=ns
 t=ast.parse((ROOT/'scripts/gr1029_helpers.py').read_text());node=next(n for n in t.body if isinstance(n,ast.FunctionDef)and n.name=='make_null');code=ast.unparse(node).replace('null1029.dylib','null1051.dylib');exec(compile(code,'null1051','exec'),ns);return ns
def score_order(ct,name):
 import struct
 data=(G/'tables/A4_A27.logs').read_bytes();logs=struct.unpack('<'+str(len(data)//8)+'d',data);assert len(logs)==729*65
 h=[0]*65
 for b,row in enumerate(ct):
  last={}
  for t,y in enumerate(row):
   if t<OPEN[b]:continue
   if y in last:h[min(64,t-last[y]-1)]+=1
   last[y]=t
 scores=[sum(logs[r*65+g]*h[g]for g in range(65))for r in range(729)];order=sorted(range(729),key=lambda r:(-scores[r],r))
 p=G/f'inputs/{name}_order.txt';p.write_text(''.join(str(i)+'\n'for i in order));write(G/f'inputs/{name}_scores.json',dict(post_open_hist=h,scores=scores,order=order));return pin(p)
def freeze():
 clock('stage2_freeze');assert read(R/'CONTROLS1051.json')['status']=='PASS'
 paths=[ROOT/'scripts'/s for s in ['as1051_common.py','as1051_build.py','as1051_engine.cpp','as1051_run.py','as1051_pilot.py','gp1040_plants.py','gr1029_helpers.py','m76_1025_null.cpp','a27_eye947_detect759.cpp','rt1023_common.py','rt1023_nulls.py']]
 f=dict(status='FROZEN_BEFORE_PLANTS',arms=['P1','RX','RXR'],alphabet=27,shape=SHAPE,unknown_roots=729,naming='free83permutation',positive_cases=4,null_cases=2,cap_positive_seconds=300,cap_null_seconds=60,portfolio_shares=[1,4],P1='unchanged1019ANNEAL60thenLDS240;outputs-onlydiagnostics',RX='1047twelve serial replicas,T=.4..12,swaps,exchangeevery32sweeps;replacesP1ANNEALonly;LDSunchanged',RXR='RX plus all729roots sorted by frozen1048 post-opening return-gap score from EACHOWNciphertext only; no cut; same order in both stages',source='1040 corrected natural-fork builder; exposed English books56602/56603;4key/source draws from shared book pool; all36Eye-topology forks; no copied-passage joins added; disclosed20/24letterjoins',seeds=dict(source='1051300000+i',key='1051400000+i',null='1051600000+i',search='1051500000+i identicalbycaseacrossarms'),nulls='two959/947structuralnulls from positive0/1; frozen fulltopology/mask/histograms/blocks preserved',accept='first complete physically legal witness only; language score never accepts',owner_rule='>=98percent characters and exact all9bodyphysicalreencryption; both complete legal planted/recovered keys certify every residual by ciphertext-equivalence; exact text trivial certificate',pilot_pass='some arm>=3/4 AND >=2morethanP1 AND all6nullcallszeroemissions; otherwiseNO_GAINandSTOP',seal='all18streams sealed before any grading or answer-derived anatomy; same executor procedural separation, noOSblindingclaim',controls=pin(R/'CONTROLS1051.json'),build=pin(R/'BUILD1051.json'),implementation=[pin(p)for p in paths],deadline=135,gate_admission='PASSonly',eye_access=False)
 write(R/'PILOT_FREEZE1051.json',f)
def generate():
 clock('stage2_generation_start');f=read(R/'PILOT_FREEZE1051.json');assert f['status']=='FROZEN_BEFORE_PLANTS'
 res=read(ROOT/'results/grow_prior_1040_20261105/RESERVATIONS1040.json');books=[]
 for b in res['books']:
  if b['book']not in[56602,56603]:continue
  b=dict(b)
  for key in ['raw','segments']:
   old=locate(b[key]['path']);assert sha(old)==b[key]['sha256'];new=G/'books'/old.name;shutil.copyfile(old,new);b[key]=pin(new)
  books.append(b)
 assert len(books)==2;ctx=source_context();nulls=null_context();cases=[]
 for i in range(4):
  pt,provenance=ctx['choose_text'](books,27,1051300000+i);assert pt is not None,provenance
  rng=random.Random(1051400000+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=physical(83,27,w,q,text=pt)[1]
  assert all(lcp(ct[j],ct[k])==target_lcp(j,k)for j,k in itertools.combinations(range(9),2))
  answer=G/f'answers/plant{i}.json';write(answer,dict(w=w,q=q,text=pt,source=provenance));p=default(ct,[row[:n]for row,n in zip(pt,SHAPE)]);p['seed']=1051500000+i
  ip=G/f'inputs/plant{i}.json';write(ip,p);cases.append(dict(name=f'plant{i}',kind='positive',input=pin(ip),answer=pin(answer),prior=score_order(ct,f'plant{i}'),cap=300,source_joins=len(provenance['joins']),book_pool=[56602,56603]))
  if i<2:
   child,cert=nulls['make_null'](ct,1051600000+i);np=dict(p,ct=child,cap=60);cp=G/f'inputs/null{i}_certificate.json';write(cp,cert);ip=G/f'inputs/null{i}.json';write(ip,np);cases.append(dict(name=f'null{i}',kind='null',input=pin(ip),certificate=pin(cp),prior=score_order(child,f'null{i}'),cap=60,null_checks=cert['checks']))
 write(R/'PILOT_INPUT_SEAL1051.json',dict(cases=cases,books=books,before_search=True,answers_separate=True,procedural_only=True));clock('stage2_generation_complete')
def run():
 clock('stage2_search_start');f=read(R/'PILOT_FREEZE1051.json')
 for row in f['implementation']:assert sha(row['path'])==row['sha256'],('FROZEN_SOURCE_CHANGED',row['path'])
 cases=read(R/'PILOT_INPUT_SEAL1051.json')['cases'];streams=[]
 for kind in ['null','positive']:
  for case in [c for c in cases if c['kind']==kind]:
   p=read(case['input']['path'])
   for arm in f['arms']:
    m=clock('pilot_before_call',case=case['name'],arm=arm);assert m+(case['cap']+30)/60<135
    hs,stages,first=portfolio(case['name']+'__'+arm,p,arm,case['cap']);streams.append(dict(case=case['name'],kind=kind,arm=arm,stages=stages,first_seconds=first,witness_count=len(hs)))
    write(G/'pilot_progress.json',streams)
 write(R/'PILOT_OUTPUT_SEAL1051.json',dict(status='ALL18STREAMS_SEALED_BEFORE_GRADING',utc=dt.datetime.now(dt.timezone.utc).isoformat(),streams=streams,answers_compared=False));clock('stage2_outputs_sealed')
def grade_all():
 clock('stage2_grading_start');seal=read(R/'PILOT_OUTPUT_SEAL1051.json');assert len(seal['streams'])==18
 cases={c['name']:c for c in read(R/'PILOT_INPUT_SEAL1051.json')['cases']};rows=[];anatomy=[]
 for stream in seal['streams']:
  case=cases[stream['case']];p=read(case['input']['path']);outs=[]
  for st in stream['stages']:
   assert sha(st['output']['path'])==st['output']['sha256'];outs +=[json.loads(s)for s in Path(st['output']['path']).read_text().splitlines()]
  hs=[r for r in outs if r['type']=='witness'];row=dict(case=stream['case'],kind=stream['kind'],arm=stream['arm'],emissions=len(hs),seconds=sum(st['seconds']for st in stream['stages']),first_seconds=stream['first_seconds'],statuses=[st['summary']['status']for st in stream['stages']],owner_pass=False)
  for h in hs:verify(h,p)
  if stream['kind']=='positive':
   ans=read(case['answer']['path']);g=grade(83,27,p['ct'],hs[0]['keyword'],hs[0]['q'],ans)if hs else dict(correct=0,total=1027,owner_pass=False,certificate='NO_COMPLETE_KEY',certified=False)
   row.update(grade=g,owner_pass=g['owner_pass']and stream['first_seconds']is not None and stream['first_seconds']<=300)
   score=read(G/f'inputs/{stream["case"]}_scores.json');true=ans['w'][0]*27+ans['w'][1];rank=sum(v>=score['scores'][true]-1e-10 for v in score['scores']);ordinal=score['order'].index(true)+1
   summaries=[st['summary']for st in stream['stages']];best=max(summaries,key=lambda s:s['best_fitness']);q=best['best_q'];bound=[i for i,v in enumerate(q)if v>=0];kw=best['best_keyword'];rootrows=[r for r in outs if r['type']=='root'];truevisits=[r for r in rootrows if r['keyword']==ans['w']]
   anatomy.append(dict(case=stream['case'],arm=stream['arm'],true_root=ans['w'],true_root_prior_rank=rank,true_root_ordinal_rank=ordinal,true_root_top5=rank<=37,true_root_visited=bool(truevisits),best_keyword=kw,best_keyword_correct=kw==ans['w'],best_depth=best['best_prefix_depth'],best_fitness=best['best_fitness'],best_bound_names=len(bound),best_unbound_names=83-len(bound),best_bound_names_equal_planted=sum(q[i]==ans['q'][i]for i in bound),naming_comparison='raw chart names against exposed planted q; meaningful as planted-chart correctness only when keyword matches',root_visits=len(rootrows),distinct_root_ids=len({tuple(r['keyword'])for r in rootrows}),true_root_forced=truevisits,evaluations=sum(s['evaluations']for s in summaries),nodes=sum(s['nodes']for s in summaries),exchange_trials=sum(s['exchange_trials']for s in summaries),exchange_accepts=sum(s['exchange_accepts']for s in summaries),selected_states=[dict(stage=st['name'],depth=st['summary']['best_prefix_depth'],keyword=st['summary']['best_keyword'],bound=sum(v>=0 for v in st['summary']['best_q']))for st in stream['stages']]))
  rows.append(row)
 counts={a:sum(r['owner_pass']for r in rows if r['arm']==a and r['kind']=='positive')for a in ['P1','RX','RXR']};nulls={a:sum(r['emissions']for r in rows if r['arm']==a and r['kind']=='null')for a in counts};passing=[a for a in counts if counts[a]>=3 and counts[a]>=counts['P1']+2 and not sum(nulls.values())]
 write(R/'ANATOMY1051.json',dict(status='SEALED_TRACE_ONLY_NO_ADDITIONAL_SEARCH',rows=anatomy,warning='Depth is physically decoded prefix length in a selected state, not correct character recovery. Complete naming can still have a physically invalid suffix. Raw name equality is chart-dependent.'))
 write(R/'PILOT1051.json',dict(verdict='PASS'if passing else'NO_GAIN',recoveries=counts,positive_cases_per_arm=4,null_emissions=nulls,null_cases_per_arm=2,passing_arms=passing,rows=rows,output_seal=pin(R/'PILOT_OUTPUT_SEAL1051.json'),owner_gate_credit=0,readable_plant_emissions=sum(r['owner_pass']for r in rows),gate_admitted=bool(passing),request_admitted=False,interpretation='capped searches unresolved, never model rejection; exposed shared-source pilot is not a fresh gate'))
 clock('stage2_complete',recoveries=counts,verdict='PASS'if passing else'NO_GAIN')
if __name__=='__main__':globals()[sys.argv[1]]()
