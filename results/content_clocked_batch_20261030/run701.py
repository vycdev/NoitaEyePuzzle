from analysis701 import *

def generate(stage,base,arms,n,null_n=0,reference_n=0):
 clock(stage+'_before');g=G/stage;g.mkdir(exist_ok=False);ts=balanced(base,n)
 save('source_jobs.json',[dict(trial=t,stage=stage) for t in ts],g);t0=time.monotonic()
 node('source701.cjs',g/'source_jobs.json',g/'source_rows.jsonl',timeout=clock(stage+'_source_before'))
 source_seconds=time.monotonic()-t0;sr=list(rows(g/'source_rows.jsonl'));sources={r['trial']:r for r in sr}
 save('SOURCE_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),source_rows=pin(g/'source_rows.jsonl'),source_jobs=pin(g/'source_jobs.json'),no_arm_ciphertext_or_statistics_yet=True),g)
 A={scope:{a:dict(n=sum(scope=='all' or r['language']==scope for r in sr),sum=sum(r['A'][a]['primary'] for r in sr if scope=='all' or r['language']==scope),any_sum=sum(r['A'][a]['any'] for r in sr if scope=='all' or r['language']==scope)) for a in arms} for scope in ('all','en','fi')}
 save(stage.upper()+'_A.json',dict(before_arm_groups=True,source_seconds=source_seconds,rows=pin(g/'source_rows.jsonl'),counts=A))
 clock(stage+'_source_checkpoint');jobs=[]
 for i,t in enumerate(ts):
  for a in ['K0',*arms]:jobs.append(dict(id=a,trial=t,stage=stage,null=i<null_n,A=sources[t]['A'].get(a,{}),source_hash=sources[t]['source_hash']))
  if i<reference_n:jobs.append(dict(id='R_6_3',trial=t,stage=stage,null=False,source_hash=sources[t]['source_hash']))
 save('jobs.json',jobs,g);t0=time.monotonic();node('worker701.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE-600,timeout=clock(stage+'_worker_before'));generation=time.monotonic()-t0
 t0=time.monotonic();rs=[]
 with (g/'rows.jsonl').open('w') as f:
  for p in rows(g/'packets.jsonl'):
   r=score(p);rs.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
   if len(rs)%256==0:print('scored',stage,len(rs),flush=True)
 scoring=time.monotonic()-t0
 save(stage.upper()+'_CHECKPOINT.json',dict(status='COMPLETE',n=n,arms=arms,null_n=null_n,reference_n=reference_n,packets=len(rs),source_prepass_seconds=source_seconds,generation_seconds=generation,scoring_seconds=scoring,packets_pin=pin(g/'packets.jsonl'),rows_pin=pin(g/'rows.jsonl')));clock(stage+'_checkpoint')
 return rs,dict(source=source_seconds,generation=generation,scoring=scoring,total=source_seconds+generation+scoring)

def exact_flip(ds):
 assert all(int(x)==x for x in ds);obs=abs(sum(ds));weights=[abs(int(x)) for x in ds if x];total=sum(weights)
 if not obs:return dict(n=len(ds),nonzero=len(weights),p=1.,observed_sum=sum(ds))
 dp=[1]+[0]*total;used=0
 for x in weights:
  for s in range(used,-1,-1):dp[s+x]+=dp[s]
  used+=x
 numerator=sum(c for s,c in enumerate(dp) if abs(2*s-total)>=obs)
 return dict(n=len(ds),nonzero=len(weights),p=numerator/2**len(weights),numerator=numerator,denominator=2**len(weights),observed_sum=sum(ds),method='Exact integer subset-sum paired sign-flip, two-sided, whole groups')

def physical():
 clock('stage2_physical_before');rs,times=generate('physical',701050000,ARMS,2,2,2)
 ps=list(rows(G/'physical/packets.jsonl'));by={(p['id'],p['trial']):p for p in ps};chars=0;nulls=0
 for p in ps:
  if p['control']:T.S.null_verify(p,by[p['parent_id'],p['trial']]);nulls+=1
  else:chars+=verify(p)
 g=G/'writer_rehearsal';g.mkdir(exist_ok=False);write_tables(json.loads(json.dumps(rs,sort_keys=True)),ARMS,base=g,prefix='CONTROL_')
 save('CONTROLS.json',dict(status='PASS',logic_repairs=1,formatting_repairs=0,independent_physical_characters=chars,original_groups=sum(not p['control'] for p in ps),own_protected_nulls=nulls,two_detectors=True,source_only_A_before_groups=True,writer_files=sorted(p.name for p in g.iterdir())))
 seal('PRE_PILOT_SEAL.json');clock('stage2_checkpoint')

def pilot():
 clock('stage3_before');checkseal('PRE_PILOT_SEAL.json');elig=load(D/'ELIGIBILITY.json')['eligible']
 rs,times=generate('pilot',701100000,elig,256,64,256);by={(r['id'],r['trial']):r for r in rs};ts=balanced(701100000,256)
 flip=exact_flip([by['K0',t]['noncommuting']-by['K0_NULL',t]['noncommuting'] for t in ts[:64]])
 instrument=flip['p']<=.05;save('INSTRUMENTS.json',dict(status='PASS' if instrument else 'FAILED_CONTROL',K0_null_noncommutation=flip))
 kills={};exposed={};meds={};kj=sum(by['K0',t]['joint'] for t in ts)
 for a in elig:
  ds=[by[a,t]['J']-by['K0',t]['J'] for t in ts];meds[a]=statistics.median(ds)
  doubles=sum(by[a,t]['doubles'] for t in ts);joints=sum(by[a,t]['joint'] for t in ts);run=sum(len(by[a,t]['run_events']) for t in ts);exact=sum(by[a,t]['exact_mask'] for t in ts)
  exposed[a]=meds[a]<-10 and (run>=3 or exact>=1)
  kills[a]='DOUBLES_KILL' if doubles else 'FLOOR_KILL' if not joints and kj>=32 else 'MAP_KILL' if meds[a]<-10 and not exposed[a] else None
 # Kills are saved before selection, tables, planning or power.
 save('PILOT_KILLS.json',dict(kills=kills,MAP_LOSS_EXPOSED=exposed,K0_joints=kj,paired_median_J_differences=meds,rule='All killed is authoritative; no power computation follows that stop'))
 alive=[a for a in elig if not kills[a]];ranking=sorted(alive,key=lambda a:(-sum(by[a,t]['exact_mask'] for t in ts),-sum(len(by[a,t]['run_events']) for t in ts),-sum(by[a,t]['group_corner'] for t in ts),-statistics.median(by[a,t]['J'] for t in ts),ARMS.index(a)));kept=ranking[:2]
 selection=dict(status='FAILED_CONTROL' if not instrument else 'SELECTED' if kept else 'ALL_KILLED',kills=kills,MAP_LOSS_EXPOSED=exposed,ranking=ranking,kept=kept,pilot_n=256,K0_joints=kj,paired_median_J_differences=meds,runtime=times)
 save('SELECTION.json',selection)
 write_tables(rs,elig,prefix='PILOT_',status='FAILED_CONTROL' if not instrument else None)
 if not kept or not instrument:
  status='FAILED_CONTROL' if not instrument else next(x for x in ('DOUBLES_KILL','FLOOR_KILL','MAP_KILL') if x in kills.values())
  save('VERDICT.json',dict(status=status,scopes=finalizer(rs,[],status if status=='FAILED_CONTROL' else None,kills),no_weights=True,main_n=0,power='NOT_RUN_RULE_STOP'))
  save('MAIN_STATUS.json',dict(status='NOT_RUN_RULE_STOP',n=0,reason=status,power_not_run=True))
 clock('stage3_pilot_checkpoint');return selection

if __name__=='__main__':{'physical':physical,'pilot':pilot}[sys.argv[1]]()
