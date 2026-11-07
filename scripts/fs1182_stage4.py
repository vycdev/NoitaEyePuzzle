"""Explicit owner-authorized freeze-then-access free-naming Eye legality ranks."""
from fs1182_common import *
from fs1182_census import firstdeath
from fs1182_readability import score
from concurrent.futures import ThreadPoolExecutor,as_completed
END=START+dt.timedelta(seconds=11700)
defs(ROOT/'scripts/m101_1175_eye.py',{'import_once'},globals())

def classify(eye,controls):
 e=eye['first_death_bracket'];cs=[x['first_death_bracket'] for x in controls]
 if eye['first_death_cell'] is not None and all(x['first_death_cell'] is not None for x in controls):
  de=eye['first_death_cell'];dc=[x['first_death_cell'] for x in controls];less=sum(x<de for x in dc);equal=sum(x==de for x in dc);greater=sum(x>de for x in dc);label='SURVIVAL_EXCESS' if less==12 else 'EARLY_DEATH_EXCESS' if greater==12 else 'NO_EXCESS'
  return dict(label=label,less=less,equal=equal,greater=greater,total=12,upper_tail_rank=(1+sum(x>=de for x in dc))/13,lower_tail_rank=(1+sum(x<=de for x in dc))/13,exact=True)
 def upper(x):return float('inf') if x[1] is None else x[1]
 less_min=sum(upper(c)<e[0] for c in cs);less_max=sum(c[0]<upper(e) for c in cs);greater_min=sum(c[0]>upper(e) for c in cs);greater_max=sum(upper(c)>e[0] for c in cs)
 label='SURVIVAL_EXCESS' if less_min==12 else 'EARLY_DEATH_EXCESS' if greater_min==12 else 'NO_EXCESS' if less_max<12 and greater_max<12 else 'UNKNOWN_CAPPED'
 return dict(label=label,less_bracket=[less_min,less_max],greater_bracket=[greater_min,greater_max],total=12,exact=False,Eye_bracket=e)

def readable_outputs(result):
 texts=[]
 for query in result['trace']:
  if not query.get('output'):continue
  rr=read(ROOT/query['output']['path'])
  for w in rr.get('witnesses',[]):
   pt=w['plaintext'];text=[''.join(ABC[a] for a in row) for row in pt];r=dict(horizon=w['horizon'],text=text)
   if w['horizon']==1027:r.update(A27_v3=score(pt),readable_candidate=score(pt)['accepted_v3'])
   texts.append(r)
 return texts

def main():
 clock('stage4_before_freeze');census=read(R/'CENSUS1182.json')['summary'];names=[x['name'] for x in census if x['label']!='UNRESOLVED'];gates=read(R/'OWNER_GATE1182.json');gated=gates['gated'];gated_R={x['name'] for x in gates['rows'] if x.get('powered') and x.get('rung')=='R'};gated_R_room=(END-dt.datetime.now(dt.timezone.utc)).total_seconds()>math.ceil(13*len(names)/2)*900+150;available=(END-dt.datetime.now(dt.timezone.utc)).total_seconds()-150;case_budget=min(600,max(1,int(available/max(1,math.ceil(13*len(names)/2))-10)))
 freeze=dict(designs=names,eligibility='Stage2iidmedian position relative to255 is certified (RIGID/FLEXIBLE); point median may remain bracketed. No unresolved threshold median gets an Eye verdict.',census=pin(R/'CENSUS1182.json'),gated=gated,packet_sha256_metadata=PACKET_SHA,input_allowlist=['results/c1k1_eye_run_20261102/generated/EYE_INPUT.json','results/redteam_invariant_1065_20261105/generated/packet1065.json','data/derived/messages.json'],framing='Canonical933/959 nine reset bodies, c0dropped,1027cells; row-major prefix first death, declared1181reset/chart conventions unchanged.',prior_knowledge='All9lengths,openingtree,49cellmask,83labels,noadjacentrepeats and copied-core facts are known. No message9holdout or independent structure is claimed.',gated_R_designs=sorted(gated_R),gated_R_route='NOT_APPLICABLE_NO_R_GATE' if not gated_R else 'MATCHED900SECOND_DECODE' if gated_R_room else 'NOT_RUN_TIME_LIMIT_FULL_MATCHED900CAPS_DO_NOT_FIT',permission='Owner/orchestrator step1182 new1687 explicitly authorizes this freeze-then-access legality branch without a recovery gate. A legal SAT witness is not recovered plaintext.',route='One ciphertext-only Eye decode only for an R-gated design; crib-only gate lacks an actual known Eye plaintext crib, so its authorized action is free-naming legality and ranks. No crib is invented.',iid_seeds={n:[1182680000+1000*NAMES.index(n)+i for i in range(6)] for n in names},opening_seeds={n:[1182680100+1000*NAMES.index(n)+i for i in range(6)] for n in names},caps=dict(full=180,prefix=60,gated_R=900),legality_schedule='If no Rgate, fair rounds give every Eye/control packet one prefix query before deeper refinement; exact binary/dyadic selection skips previously capped points, no repeated prefix call, Stage4deadline closes remaining brackets.',stage_end=END.isoformat(),prefix_queries_end=(END-dt.timedelta(seconds=90)).isoformat(),closeout_reserve_seconds=90,rank_labels='Strict Eyeoutlives all12 =>SURVIVAL_EXCESS; strictly earlier than all12=>EARLY_DEATH_EXCESS; otherwiseNO_EXCESS when ranks resolvable, elseUNKNOWN_CAPPED. RIGIDresults are uninformative unless Eyeoutlives everycontrol. Minimum one-sided rank probability1/13, exploratory acrossdesigns, no new SIGNAL.',files=[pin(ROOT/p) for p in ['scripts/fs1182_native.cpp','scripts/fs1182_engine.py','scripts/fs1182_cp.py','scripts/fs1182_solver.py','scripts/fs1182_common.py','scripts/fs1182_census.py','scripts/fs1182_stage4.py','scripts/fs1182_ranker.py','scripts/fs1182_readability.py','scripts/fs1182_replay.py']],readability=pin(R/'READABILITY1182.json'),chart_control=pin(R/'CHART_CONTROL1182.json'),dependencies=pin(R/'DEPENDENCIES1182.json'),compiled_engine=pin(G/'fs1182.dylib'),tables=pin(G/'pinned/finite_tables.json'))
 write(R/'FREEZE1182.json',freeze);checkpoint('FREEZE1182 explicit Eye legality permission fixed designs and12matched controls')
 if not names:
  write(R/'EYE_LEGALITY1182.json',dict(status='EMPTY_NO_RESOLVED_MEDIAN',rows=[],Eye_imports=0,reason='No Stage2threshold median is resolved; no design qualifies for the requested leftover. No Eye input read or hash.'));clock('stage4_complete',Eye_imports=0);checkpoint('stage4 empty resolved-median set no Eye access');return
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main']).returncode==0
 assert not (R/'EYE_IMPORT1182.json').exists();ct,receipt=import_once();assert list(map(len,ct))==L;write(G/'inputs/eye_once.json',dict(ciphertext=ct));write(R/'EYE_IMPORT1182.json',receipt|dict(freeze_commit=commit,freeze_pushed=True,Eye_imports=1))
 jobs=[]
 for n in names:
  jobs.append((n,'Eye',None,ct))
  for mode in ('iid','opening'):
   for seed in freeze[mode+'_seeds'][n]:jobs.append((n,mode,seed,random_packet(seed,mode=='opening')))
 def work(arg):
  n,mode,seed,packet=arg;tag=f'eye_{n}_{mode}_{seed if seed is not None else "actual"}'
  if n in gated_R and gated_R_room:
   ip=G/f'inputs/{tag}_R.json';op=G/f'outputs/{tag}_R.json';write(ip,dict(name=n,ct=packet,seconds=899.5,tag=tag+'_R',first_death=True));m=child('scripts/fs1182_engine.py',[ip,op],900,tag+'_R');rr=read(op) if op.exists() else dict(status='CAPPED',first_death_cell=None,first_death_bracket=[1,None],cap_count=1,witnesses=[])
   rr['trace']=[dict(horizon=1027,status=rr['status'],input=pin(ip),output=pin(op) if op.exists() else None,monitor_reason=m['reason'])];rr['route']='ONE_GATED_R_DECODE' if mode=='Eye' else 'MATCHED_R_CONTROL'
  else:
   deadline=min(END,dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=case_budget));rr=firstdeath(n,packet,tag,deadline);rr['route']='EXPLICIT_FREE_NAMING_LEGALITY'
  rr.update(name=n,mode=mode,seed=seed);rr['returned_texts']=readable_outputs(rr);write(G/f'outputs/{tag}_case.json',rr);return rr
 results=[]
 if not gated_R:
  from fs1182_ranker import run as fair_run
  results=fair_run(jobs,END-dt.timedelta(seconds=90))
  for rr in results:
   rr['returned_texts']=readable_outputs(rr);tag=f"eye_{rr['name']}_{rr['mode']}_{rr['seed'] if rr['seed'] is not None else 'actual'}";write(G/f'outputs/{tag}_case.json',rr)
 else:
  with ThreadPoolExecutor(max_workers=2) as pool:
   futures=[pool.submit(work,j) for j in jobs]
   for f in as_completed(futures):
    rr=f.result();results.append(rr);print('EYE_LEGALITY_RESULT',rr['name'],rr['mode'],rr['seed'],rr['first_death_bracket'],flush=True);write(R/'EYE_PROGRESS1182.json',dict(completed=len(results),total=len(jobs),rows=[{k:v for k,v in x.items() if k not in ('trace','returned_texts')} for x in results]))
 rows=[]
 for n in names:
  eye=next(x for x in results if x['name']==n and x['mode']=='Eye');controls=[x for x in results if x['name']==n and x['mode']!='Eye'];rank=classify(eye,controls);label=next(x['label'] for x in census if x['name']==n);informative=label!='RIGID' or rank['label']=='SURVIVAL_EXCESS';rows.append(dict(name=n,flexibility=label,Eye=eye,controls=controls,rank=rank,informative=informative,scope='Exact finite-model legality only; a random-matched rejection of a rigid design is uninformative.'))
 write(R/'EYE_LEGALITY1182.json',dict(status='COMPLETE',rows=rows,Eye_imports=1,readable_candidates=[dict(name=x['name'],mode=x['mode'],text=t) for x in results for t in x['returned_texts'] if t.get('readable_candidate')],gated_R_decode_note='No gated route exists unless OWNER_GATE1182 lists a passed R rung.'))
 from fs1182_replay import replay
 replay_receipt=replay(eye=True);write(G/'outputs/eye_replay_full.json',replay_receipt);write(R/'EYE_REPLAY1182.json',{k:v for k,v in replay_receipt.items() if k!='files'}|dict(manifest=pin(G/'outputs/eye_replay_full.json'),replayed_inside_Stage4_access_window=True))
 clock('stage4_complete',designs=len(names),Eye_imports=1);checkpoint('stage4 exact Eye first-death ranks and12matched controls per resolved design')
if __name__=='__main__':main()
