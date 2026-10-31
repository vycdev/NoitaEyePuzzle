print('777_CAMPAIGN_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from consume777 import *
def no24(s):
 for a,b,f in S.TREE:
  for at in range(f+1,min(L[a],L[b])-23):
   if s['pt'][a][at:at+24]==s['pt'][b][at:at+24]:return(a,b,at)
 return None
def packet_for(s,k,a,stage):
 q=B.packet(s,k,a,stage);q.update(settling=s.get('settling',0),back=0)
 if a in BUILT:q['fair_plan_hash']=s['fair_plan_hash']
 return q
def measured(q):
 r=measure(q);a=q['id'].removesuffix('_NULL');r.update(settling=q.get('settling',0),back=q.get('back',0))
 if a in BUILT:r.update(fair_plan_hash=q['fair_plan_hash'],law_seal=digest([a,FAMILY[a],3]))
 return r
def prepare_sources(t,i,arms,secs):
 sources={}
 for a in arms:
  dial='BACK3'if a in BUILT else a.split('_')[-1]
  if dial in sources:continue
  tic=time.monotonic()
  if dial=='BACK3':s,why=source(t,i,3)
  else:s=B.make_source(t,i,dial);why=no24(s)
  secs['source_'+dial]+=time.monotonic()-tic
  if why is not None:return sources,why
  sources[dial]=s
 return sources,None
def run(stage,n,base,arms,nulln):
 clock(stage+'_before',n=n,arms=arms,nulls=nulln);native();folder=G/stage;folder.mkdir(exist_ok=True);assert not(folder/'rows.jsonl').exists()
 jobs=[dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(n+64)];kk=keys(jobs,folder/'keys');counts=collections.Counter();nulls=collections.Counter();langs=collections.Counter();drops=[];secs=collections.Counter();started=time.monotonic();accepted=0;i=0
 with(folder/'packets.jsonl').open('x')as pf,(folder/'rows.jsonl').open('x')as rf,(folder/'sources.jsonl').open('x')as sf:
  while accepted<n:
   clock_now=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();assert clock_now<12900,'delivery reserve'
   if i>=len(jobs):raise RuntimeError('more than64 dropped draws; cell INCOMPLETE')
   t=base+i;lang='en'if i%2==0 else'fi'
   if langs[lang]>=n//2:i+=1;continue
   sources={};packets=[];records=[];newnulls=[];why=None
   try:
    sources,why=prepare_sources(t,i,arms,secs)
    if why is not None:
     drops.append(dict(trial=t,index=i,why=why,all_cells=True,attempted_packets=[],all_sources_checked_before_cipher=True));save(stage.upper()+'_DROPS.json',dict(drops=drops));i+=1;continue
    for a in arms:
     dial='BACK3'if a in BUILT else a.split('_')[-1]
     s=sources[dial];k=make_key(a,kk[t]['keys']['R_6_3'],t)if a in BUILT else kk[t]['keys']['R_6_3'if a=='R_6_3_W2'else'K0']
     tic=time.monotonic();q=packet_for(s,k,a,stage);secs['codec']+=time.monotonic()-tic;tic=time.monotonic();r=measured(q);secs['counter']+=time.monotonic()-tic;rowcheck(r,stage);packets.append(q);records.append(r)
     want=nulln.get(a,0)
     if nulls[a,lang]<want//2:
      tic=time.monotonic();qn=B.null_packet(q);qn.update(settling=q['settling'],back=q['back'])
      if a in BUILT:qn['fair_plan_hash']=q['fair_plan_hash']
      secs['null']+=time.monotonic()-tic;tic=time.monotonic();rn=measured(qn);secs['null_counter']+=time.monotonic()-tic;rowcheck(rn,stage);packets.append(qn);records.append(rn);newnulls.append((a,lang))
   except AssertionError as e:
    if len(e.args)==1 and isinstance(e.args[0],tuple)and len(e.args[0])==2 and e.args[0][1]==-2:why=dict(kind='no_value_null',detail=str(e))
    else:raise
   if why is not None:
    drops.append(dict(trial=t,index=i,why=why,all_cells=True,attempted_packets=[dict(id=q['id'],hash=digest(q))for q in packets]));save(stage.upper()+'_DROPS.json',dict(drops=drops));i+=1;continue
   for s in sources.values():sf.write(canon(s)+'\n')
   for q,r in zip(packets,records):pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[r['id']]+=1
   for k in newnulls:nulls[k]+=1
   accepted+=1;langs[lang]+=1;i+=1
   if accepted%64==0:pf.flush();rf.flush();sf.flush();clock(stage+'_progress',accepted=accepted,attempted=i,counts=dict(counts),seconds=time.monotonic()-started,drops=len(drops))
 expected={a:n for a in arms};expected.update({a+'_NULL':nn for a,nn in nulln.items()if nn});rs=list(rows(folder/'rows.jsonl'));validate(rs,expected,stage);z=tables(rs,expected,stage);save(stage.upper()+'_TABLES.json',z);(D/(stage.upper()+'_TABLES.md')).write_text(renderer(z,{a:'DESCRIPTIVE_PENDING_FINAL'for a in arms if a in BUILT}));save(stage.upper()+'_TIMING.json',dict(n=n,arms=arms,nulln=nulln,expected=expected,actual=dict(counts),seconds=time.monotonic()-started,components=dict(secs),drops=drops,drop_fraction=len(drops)/(n+len(drops)),incomplete_from_drop=len(drops)/(n+len(drops))>.01,balanced=dict(langs),attempted=i));return rs,z
def kills(rs,arms):
 demoted=read(D/'KILL_CONTROLS.json')['demoted'];out={}
 for a in arms:
  xs,ys=join(rs,a,'R_6_3_W2',strict=True);s2=statistics.median(x['S2']for x in xs);delta=statistics.median(x['J']-y['J']for x,y in zip(xs,ys));am=sum(x['MF']for x in xs);bm=sum(y['MF']for y in ys);pp=ptest([y['MF']for y in ys],[x['MF']for x in xs]);rank=mid([x['Omega']for x in xs if x['Omega']is not None],EYE_OMEGA);place=2*min(rank,1-rank)if rank is not None else None
  raw=dict(NO_DOUBLE_KILL=any(x['doubles']for x in xs),BAND_KILL=not 45<=s2<=95,MAP_KILL=delta< -10,FLOOR_KILL=am<bm/2 and pp['p_R']<.01,GAP_KILL=place is None or place<=.02);binding={k:v for k,v in raw.items()if k not in demoted}
  out[a]=dict(raw=raw,binding=binding,killed=any(binding.values()),S2=s2,J_delta=delta,MF=[am,bm],floor_p=pp['p_R'],Omega_placement=place,margin=dict(S2_low=s2-45,S2_high=95-s2,MAP=delta+10,MF_half=am-bm/2))
 return out
def power_z(pvalues,nullcount):
 g=dict(within_CMm5={f:dict(inside=False)for f in ['R','J','M']},late_given_CMm5=dict(rate=0),scalar=dict(E8=dict(median=.3),S2=dict(median=66)),raw_bins=[dict(median=4)],Omega_two_sided_placement=1)
 z=dict(groups={'A/all':g,'A_NULL/all':dict(events=dict(CMm5=dict(k=int(nullcount))))},comparisons={})
 for r,p in zip(REFS+['A_NULL'],pvalues):
  if r in REFS:z['groups'][r+'/all']={}
  z['comparisons']['A:'+r+'/all']=dict(CMm5=dict(p_R=float(p)),LATE4=dict(p_R=1.))
 return z
def power(n=3072,nn=1536,reps=4000):
 clock('power_before',n=n,nulln=nn);old=state();test=dict(old,controls_done=True,failed_control=False,complete=True,instrument=True,eligible=True,killed=False,powered=True);seal(test);rng=np.random.default_rng(777050000+n);bounds=[]
 for d in range(n+1):
  if tail(d,0)>=.01:critical=None
  else:
   lo,hi=0,d
   while lo<hi:
    m=(lo+hi)//2
    if tail(m,d-m)<.01:hi=m
    else:lo=m+1
   critical=lo
  for w in ([d]if critical is None else[critical-1,critical]):
   p=tail(w,d-w);label=finalizer(power_z([p,0.,0.,0.],0),'A');assert(label=='PARTIAL')==(p<.01)
  bounds.append(dict(discordances=d,first_passing_favourable=critical))
 save('POWER_BOUNDARIES.json',dict(n=n,boundaries=bounds,minimum_favourable=7,through_actual_finalizer=True))
 plans={}
 for rate in [.015,.0075]:
  labs=collections.Counter()
  for rep in range(reps):
   ac=int(rng.binomial(n,rate));pvalues=[]
   for pb in [.0032,.0056,.0049]:
    both=int(rng.binomial(ac,pb));loss=int(rng.binomial(n-ac,pb));pvalues.append(tail(ac-both,loss))
   anc=int(rng.hypergeometric(ac,n-ac,nn));both=int(rng.binomial(anc,.0002));loss=int(rng.binomial(nn-anc,.0002));pvalues.append(tail(anc-both,loss));label=finalizer(power_z(pvalues,both+loss),'A');labs[label]+=1
  k=sum(labs[x]for x in ['PARTIAL','CANDIDATE']);plans[str(rate)]=dict(n=n,nulln=nn,reps=reps,power=k/reps,exact95=interval(k,reps),labels=dict(labs))
 # Full serialized fixture to power-adapter parity at both positive and negative branches.
 from control777 import fixture
 template=next(rows(G/'menu/rows.jsonl'));parity=[]
 for label in ['CANDIDATE','PARTIAL','NONE','NULL_REACHES']:
  rr=fixture(template,label);z=tables(rr,dict(collections.Counter(r['id']for r in rr)),'fixture');d=primitives(z,'A');ad=power_z(d['CMm5_p'],d['null_corners']);actual=finalizer(z,'A');adapted=finalizer(ad,'A');assert (actual in ['CANDIDATE','PARTIAL'])==(adapted in ['CANDIDATE','PARTIAL']);parity.append(dict(fixture=label,full=actual,adapter=adapted))
 seal(old);out=dict(plans=plans,planning_references=dict(K0_W1=.0032,K0_F1=.0056,R_6_3_W2=.0049,own_null=.0002),powered=plans['0.015']['power']>=.8,half_rate_sensitivity_only=True,adapter_parity=parity,scope='Independent baseline/null coupling conditional on a shared original success count; whole-rule positive-power adapter through real finalizer. Qualitative CANDIDATE conditions intentionally fail, so positive labels are PARTIAL.');save('POWER_'+str(n)+'.json',out);return out
def pilot():
 clock('stage5_before');assert state()['controls_done'];assert all(x['status']=='DONE'and(D/x['receipt']).exists()for x in read(D/'CONTROL_CHECKLIST.json')['controls']if x['classification']=='VERDICT');arms=read(D/'MENU_SELECTION.json')['selected'];assert arms
 save('FIRST_STAGE5_BLOCK.json',dict(clock=clock('first_stage5_block'),code={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cjs','.cpp']},checklist_hash=sha(D/'CONTROL_CHECKLIST.json'),ledger_hash=sha(D/'CONTROL_LEDGER.json'),family_hash=FAMILY_SEAL))
 st=state();st['stage5_started']=True;seal(st);rs,z=run('pilot',256,777100000,arms+['K0_W1','R_6_3_W2'],{a:64 for a in arms+['K0_W1','R_6_3_W2']})
 kk=kills(rs,arms);save('PILOT_KILLS.json',kk);x,y=join(rs,'K0_W1','R_6_3_W2',strict=True);runp=ptest([r['RUN5']for r in x],[r['RUN5']for r in y]);early=ptest([r['bins'][0]<=6 for r in y],[r['bins'][0]<=6 for r in x]);inst=runp['p_R']<.01 and early['p_R']<.01;save('INSTRUMENT.json',dict(passed=inst,RUN5_K0W1_above_R63W2=runp,bin1_R63W2_above_K0W1=early,fresh_pilot_only=True))
 st=state();st['instrument']=inst;survivors=[a for a in arms if not kk[a]['killed']];st['killed']=not survivors;seal(st)
 if survivors:p=power();st=state();st['powered']=p['powered'];seal(st)
 else:save('POWER_NOT_RUN.json',dict(reason='fully killed menu; explicit no-power rule'))
 survivors.sort(key=lambda a:(-z['groups'][a+'/all']['events']['LCM']['k'],-z['groups'][a+'/all']['events']['CMm5']['k'],-sum(r['LATE4']and r['gates']['S2_band']and r['gates']['bin1']and r['gates']['bin2']for r in rs if r['id']==a),arms.index(a)));chosen=survivors[:2];tim=read(D/'PILOT_TIMING.json');rate=tim['seconds']/256
 n=3072;refs=REFS[:];shrinks=[];remaining=12900-clock('stage5_allocation')['awake_seconds']-1200
 forecast=lambda cells,refs,n:rate*(n/256)*256*(len(cells)+len(refs))/(len(arms)+2)
 if forecast(chosen,refs,n)>remaining and len(chosen)>1:chosen=chosen[:1];shrinks.append('one cell only')
 if forecast(chosen,refs,n)>remaining:refs.remove('K0_F1');shrinks.append('K0_F1 NOT_RUN')
 if forecast(chosen,refs,n)>remaining:n=2048;shrinks.append('all primaries2048/nulls proportional');p=power(n,n//2);st=state();st['powered']=p['powered'];seal(st)
 save('MAIN_ALLOCATION.json',dict(cells=chosen,refs=refs,n=n,nulln=n//2,shrink=shrinks,measured_pilot_seconds=tim['seconds'],forecast_seconds=forecast(chosen,refs,n),available_before_validation_delivery=remaining,no_doubled_forecast=True,nominal_main75min_borrow_unused=True,unused_early_stage_allowance_seconds=max(0,6000-clock('stage5_end_forecast')['awake_seconds'])))
 checkpoint('stage5',passed=True,instrument=inst,killed=kk,chosen=chosen)
def main():
 clock('stage6_before');a=read(D/'MAIN_ALLOCATION.json');cells=a['cells']
 if not cells:save('MAIN_STATUS.json',dict(status='NOT_RUN',reason='fully killed menu'));st=state();st['complete']=not read(D/'PILOT_TIMING.json')['incomplete_from_drop'];seal(st);checkpoint('stage6',status='NOT_RUN',reason='KILLED');return
 n=a['n'];rs,z=run('main',n,777200000,cells+a['refs'],{c:a['nulln']for c in cells});st=state();st['complete']=n>=2048 and not read(D/'MAIN_TIMING.json')['incomplete_from_drop'];st['killed']=False;seal(st);labels={c:finalizer(z,c)for c in cells};save('VERDICT.json',dict(cells=labels,ledger_hash=sha(D/'CONTROL_LEDGER.json'),primitives={c:primitives(z,c)for c in cells},scoreboard_for_lead_review_only=True));(D/'MAIN_TABLES.md').write_text(renderer(z,labels));save('MAIN_STATUS.json',dict(status='COMPLETE'if st['complete']else'INCOMPLETE',n=n));checkpoint('stage6',labels=labels,n=n)
if __name__=='__main__':globals()[sys.argv[1]]()
