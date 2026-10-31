print('771_CAMPAIGN_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from source771 import *
from decision771 import tables,finalizer,renderer,seal,state,join
def draw(stage,laws,machines,n,nn,base,baseline_n=0):
 clock(stage+'_before');native();folder=G/stage;folder.mkdir(exist_ok=True);assert not(folder/'rows.jsonl').exists(),'no silent append'
 timings=collections.Counter();allrows=[];counts=collections.Counter();start=time.monotonic();kag={};theory={}
 from kernel771 import engine,count
 lib=engine()
 with Node()as node,(folder/'sources.jsonl').open('w')as sf,(folder/'packets.jsonl').open('w')as pf,(folder/'rows.jsonl').open('w')as rf:
  for ix in range(max(n,baseline_n)):
   t=trial(base,ix);srcs={};now=time.monotonic()
   for law in(['BASELINE']if ix<baseline_n else[])+(laws if ix<n else[]):
    s=guarded_source(node,law,t,ix);assert s.get('status','ok')=='ok',(law,t,s);s.update(index=ix,w=2)
    if law!='BASELINE':audit_final(s)
    else:source_check(s)
    sf.write(canon(s)+'\n');srcs[law]=s
   timings['source']+=time.monotonic()-now;now=time.monotonic();ks=node.call(dict(mode='keys',A=next(iter(srcs.values()))['A'],trial=t));timings['keys']+=time.monotonic()-now
   if 'K0_LOW'in machines:
    ks['K0_LOW']=node.call(dict(mode='low',A=next(iter(srcs.values()))['A'],language=next(iter(srcs.values()))['language'],trial=t))
   for law,s in srcs.items():
    for m in machines:
     cell=law+'__'+m;now=time.monotonic();q=W.packet(s,ks[m],cell,stage);timings['codec_physical']+=time.monotonic()-now;now=time.monotonic();r=measured(q);timings['counter']+=time.monotonic()-now
     assert r['doubles']==0,'NO_DOUBLE kill';pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');allrows.append(r);counts[cell]+=1
     a,b=count(q,lib)
     for kk in [cell,cell+'/'+q['language']]:
      if kk not in kag:kag[kk]=np.zeros_like(a);theory[kk]=np.zeros_like(b)
      kag[kk]+=a;theory[kk]+=b
     if ix<nn and law!='BASELINE':
      now=time.monotonic();nq=W.null_packet(q);timings['null_channel']+=time.monotonic()-now;now=time.monotonic();nr=measured(nq);timings['null_counter']+=time.monotonic()-now;assert nr['doubles']==0;pf.write(canon(nq)+'\n');rf.write(canon(nr)+'\n');allrows.append(nr);counts[cell+'_NULL']+=1
   if ix%64==63:clock(stage+'_progress',trials=ix+1,elapsed=time.monotonic()-start)
 save(stage.upper()+'_TIMING.json',dict(seconds=time.monotonic()-start,components=dict(timings),rows=len(allrows),counts=dict(counts),all_originals_physical_roundtrip=True,all_sources_independently_checked=True,all_nulls_inverse_transport_checked=True))
 full={k:summarize(v,theory[k])for k,v in kag.items()};save('kernel_counts.json',full,folder)
 save(stage.upper()+'_KERNEL_COUNTS.json',dict(role='DESCRIPTIVE',full_path=str((folder/'kernel_counts.json').relative_to(ROOT)),full_sha256=sha(folder/'kernel_counts.json'),groups={k:{f:v[f]for f in ['pooled','lag_spreads','label']}for k,v in full.items()}))
 return allrows
def eligible(v):
 return bool(v)and sum(r['gates']['S2_band']for r in v)/len(v)>=.25 and sum(r['largest']<=5 for r in v)/len(v)>=.10 and .85*363<=statistics.median(r['R']for r in v)<=1.15*363 and .85*111<=statistics.median(r['J']for r in v)<=1.15*111
def rank(v,j):return[-sum(r[f]for r in v)for f in ['CM5F','NOBIN5F','CM5','NOBIN5']]+[statistics.median(r['histogram_distance']for r in v),j]
def frontier():
 clock('stage4_before');laws=load(P/'SOURCE_AUDIT.json')['surviving'];save('FRONTIER_RULE_FREEZE.json',dict(eligibility='S2-band share>=.25, largest<=5 share>=.10, R/J medians within15%',rank=['CM5F','NOBIN5F','CM5','NOBIN5','median histogram distance','setting order'],reference_margins=dict(WHOLE_K0=.39-.25,WHOLE_R63=.19-.25,OVERLAP_K0=.31-.25,OVERLAP_R63=.11-.25),selection='Eligible on either machine admits both machines; at most one TILE source. No median S2 gate.'))
 if not laws:save('FRONTIER_TABLES.json',dict(status='NO_ELIGIBLE_ARM',reason='No legal TILE source'));save('CHOSEN.json',dict(tile=None,status='NO_ELIGIBLE_ARM'));checkpoint(4,status='DONE',chosen=None);return
 rr=draw('frontier',laws,['K0','R_6_3'],64,0,771520000);z=tables(rr,[],'frontier');options=[]
 for j,law in enumerate(laws):
  vv={m:[r for r in rr if r['id']==law+'__'+m]for m in ['K0','R_6_3']};ee={m:eligible(v)for m,v in vv.items()};options.append(dict(law=law,eligible=any(ee.values()),machines=ee,score=min(rank(v,j)for v in vv.values())))
 ranked=sorted(options,key=lambda x:x['score']);chosen=next((x['law']for x in ranked if x['eligible']),None);save('FRONTIER_TABLES.json',z);save('FRONTIER_RANK.json',dict(options=ranked));save('CHOSEN.json',dict(tile=chosen,status='ELIGIBLE'if chosen else'NO_ELIGIBLE_ARM'));checkpoint(4,status='DONE',chosen=chosen)
def pilot():
 clock('stage5_before');tile=load(P/'CHOSEN.json')['tile'];laws=['WHOLE_L36_B210']+([tile]if tile else[]);rr=draw('pilot',laws,['K0','R_6_3'],256,64,771530000,256);cells=[law+'__'+m for law in laws for m in ['K0','R_6_3']];save('PILOT_TABLES.json',tables(rr,cells,'pilot'))
 from power771 import run
 powered=run();s=state();s.update(powered=powered,tile_eligible=bool(tile));seal(s)
 tim=load(P/'PILOT_TIMING.json')['components'];forecast={k:2*v*(1536/64 if k in ['null_channel','null_counter']else 3072/256)for k,v in tim.items()};save('MAIN_FORECAST.json',dict(components_doubled=forecast,total_doubled_seconds=sum(forecast.values()),primary_n=3072,null_n=1536,baseline_n=2048,report_only_n=1024));checkpoint(5,status='DONE',powered=powered)
def ready():
 now=datetime.datetime.now(datetime.timezone.utc)
 observation=load(P/'ORIGIN_769_OBSERVATION.json')if(P/'ORIGIN_769_OBSERVATION.json').exists()else None
 return bool(observation and observation.get('step769_commit_on_origin'))or now>=datetime.datetime(2026,10,31,12,45,tzinfo=datetime.timezone.utc),dict(utc=now.isoformat(),origin_observation=observation,time_fence='2026-10-31T12:45:00Z',read_scope='origin commit metadata only, obtained by command-local configured Git in a tool TTY; no769/770 note/result reads')
def main():
 clock('stage6_before');ok,fence=ready();save('MAIN_SCHEDULING_FENCE.json',dict(ready=ok,**fence));assert ok,'Scheduling fence not yet released'
 save('MAIN_STATUS.json',dict(status='RUNNING',started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),fence='MAIN_SCHEDULING_FENCE.json'))
 tile=load(P/'CHOSEN.json')['tile'];laws=['WHOLE_L36_B210']+([tile]if tile else[]);n,nn,nb=3072,1536,2048;forecast=load(P/'MAIN_FORECAST.json')['total_doubled_seconds'];remaining=STOP-time.time();shrink=[]
 # Full expected30m plus20m validation is reserved. Frozen shrink is time only.
 expected=forecast/2
 if remaining<expected+1200+360:shrink.append('report-only')
 if remaining<expected+1200:nb=1024;shrink.append('baseline1024')
 if remaining<max(1800,expected*.75)+1200:n=2048;nn=1024;shrink.append('primary2048')
 s=state();s['complete']=n==3072;seal(s);cells=[law+'__'+m for law in laws for m in ['K0','R_6_3']]
 trialsets={name:{trial(base,i)for i in range(count)}for name,base,count in [('source_audit',771510000,64),('frontier',771520000,64),('pilot',771530000,256),('main',771700000,n),('report_overlap',771800000,1024),('report_low',771900000,1024)]}
 for a,b in itertools.combinations(trialsets,2):assert trialsets[a].isdisjoint(trialsets[b]),'cross-cohort trial collision'
 save('TRIAL_NAMESPACE_FREEZE.json',dict(status='PASS',ranges={name:dict(n=len(ts),minimum=min(ts),maximum=max(ts),trial_set_hash=digest(sorted(ts)))for name,ts in trialsets.items()},all_cross_cohort_sets_disjoint=True,meaning='Fresh main/report ranges separated by100000 before any main draw; no pilot/frontier pooling or reused trial key.'))
 save('MAIN_ALLOCATION.json',dict(n=n,null_n=nn,baseline_n=nb,shrink=shrink,incomplete=n!=3072,primary_cells=cells,report_only=('NOT_RUN_TIME_SHRINK'if shrink else'PLANNED'),forecast_seconds_doubled=forecast,forecast_seconds_measured=expected,allocation_clock='Owner instruction charges Stage6 expected30m, rather than nominal70m. Measured pilot expectation used for time-only allocation; doubled forecast is retained alongside it.'))
 save('MAIN_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code={f.name:sha(f)for f in P.iterdir()if f.suffix in ['.py','.cjs','.cpp']},controls=sha(P/'CONTROL_LEDGER.json'),settings=sha(P/'SETTINGS.json'),allocation=sha(P/'MAIN_ALLOCATION.json'),receipt_pins={name:sha(P/name)for name in ['INPUT_PINS.json','ADDITIONAL_REFERENCE_PINS.json','BOOK_PINS.json','KERNEL_TABLES.json','HOLDOUT.json','CAPACITY.json','SOURCE_PREDICTION_SEAL.json','CHOSEN.json','FRONTIER_RULE_FREEZE.json','POWER.json','PROTOCOL.json','TRIAL_NAMESPACE_FREEZE.json','MERGE_OVERLAP_CONTROL.json','SOURCE_MERGE_PREDICTIONS_LATE.json','R63_DELAY_THEORY.json','KERNEL_LOW.json','CAPACITY_LOW.json','EYE_RECEIPT_VALUES.json','SAVED_LOW_AVAILABILITY.json']},native_pins={f.name:sha(f)for f in G.glob('*.dylib')},pilot_excluded=True,frontier_excluded=True))
 rr=draw('main',laws,['K0','R_6_3'],n,nn,771700000,nb);z=tables(rr,cells,'main');save('MAIN_TABLES.json',z);v=finalizer(z,cells);save('FINAL_LABEL.json',v);(P/'FINAL_LABEL.txt').write_text(renderer(v));checkpoint(6,status='DONE',labels=v)
 if not shrink:
  r=draw('report_overlap',['OVERLAP_L36_B140'],['K0','R_6_3'],1024,0,771800000);save('REPORT_OVERLAP_TABLES.json',tables(r,[],'report_overlap'))
  r=draw('report_low',['WHOLE_L36_B210'],['K0_LOW'],1024,0,771900000);save('REPORT_LOW_TABLES.json',tables(r,[],'report_low'))
 else:save('REPORT_ONLY_STATUS.json',dict(status='NOT_RUN',reason='Frozen time shrink; unstarted is not zero'))
 save('STAGE6_REPORT_CHECKPOINT.json',dict(clock=clock('stage6_report_checkpoint'),report_only='DONE'if not shrink else'NOT_RUN'))
 save('MAIN_STATUS.json',dict(status='DONE',primary_n=n,null_n=nn,baseline_n=nb,report_only='DONE'if not shrink else'NOT_RUN',ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
