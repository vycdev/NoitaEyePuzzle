print('780_CAMPAIGN_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reduce780 import *
def run(stage,n,base,arms,nulln,reportn=0):
 clock(stage+'_before',n=n,arms=arms,nulln=nulln,reportn=reportn);native();folder=G/stage;folder.mkdir(exist_ok=True);assert not(folder/'rows.jsonl').exists();jobs=[dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(n+512)];kk=keys780(jobs,folder/'keys');secs=collections.Counter();counts=collections.Counter();nullct=collections.Counter();langs=collections.Counter();drops=[];accepted=0;i=0;started=time.monotonic();orbit=collections.Counter()
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf:
  while accepted<n:
   assert(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<11700,'validation/delivery reserve'
   assert i<len(jobs),'source draw buffer exhausted';t=base+i;lang='en'if i%2==0 else'fi'
   if langs[lang]>=n//2:i+=1;continue
   sources={};bad=[];records=[];packets=[];newnull=[];cause=None
   # The complete global source filter runs before every encoder, including
   # the source for the report-only objects whose ciphers are deferred.
   kinds=list(dict.fromkeys(spec(a)for a in arms))
   if accepted<reportn and 'BX'not in kinds:kinds.append('BX')
   for kind in kinds:
    tic=time.monotonic();s=source780(t,i,kind,3 if kind in ['SB3L','BX']else 0);secs['source_'+kind]+=time.monotonic()-tic;sources[kind]=s;why=no24(s['pt'])
    if why:bad.append(dict(kind=kind,why=why))
   if bad:
    drops.append(dict(trial=t,index=i,type='SOURCE_NO24',sources=bad,all_cells=True,encoder_calls=0));i+=1;continue
   try:
    for a in arms:
     cause=a;s=sources[spec(a)];tic=time.monotonic();k=make_key780(a,kk[t]['keys'],t);key_geometry(k,a)
     if a.startswith(('TW','TWS')):orbit[a,LAW.orbit(k)]+=1
     q=packet780(s,k,a,stage);secs['codec_key']+=time.monotonic()-tic;tic=time.monotonic();r=measure780(q);secs['counter']+=time.monotonic()-tic;rowcheck(r,stage);assert r['doubles']==0,'NO_DOUBLE';packets.append(q);records.append(r)
     if nullct[a,lang]<nulln.get(a,0)//2:
      cause=a+'_NULL';tic=time.monotonic();qn=null780(q);secs['null_channel']+=time.monotonic()-tic;tic=time.monotonic();rn=measure780(qn);secs['counter_null']+=time.monotonic()-tic;rowcheck(rn,stage);assert rn['doubles']==0,'NO_DOUBLE';packets.append(qn);records.append(rn);newnull.append((a,lang))
   except AssertionError as e:
    if len(e.args)==1 and isinstance(e.args[0],tuple)and len(e.args[0])==2 and e.args[0][1]==-2:
     drops.append(dict(trial=t,index=i,type='NO_VALUE',cell=cause,all_cells=True,detail=repr(e),attempted=[dict(id=q['id'],hash=digest(q))for q in packets]));i+=1;continue
    raise
   for s in sources.values():sf.write(canon(s)+'\n')
   for q,r in zip(packets,records):pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[r['id']]+=1
   for z in newnull:nullct[z]+=1
   accepted+=1;langs[lang]+=1;i+=1
   if accepted%64==0:
    pf.flush();rf.flush();sf.flush();clock(stage+'_progress',accepted=accepted,attempted=i,rows=sum(counts.values()),seconds=time.monotonic()-started,source_drops=sum(d['type']=='SOURCE_NO24'for d in drops),no_value_drops=sum(d['type']=='NO_VALUE'for d in drops));save(stage.upper()+'_DROPS.json',dict(drops=drops))
 expected={a:n for a in arms};expected.update({a+'_NULL':nn for a,nn in nulln.items()if nn});rs=list(rows(folder/'rows.jsonl'));validate(rs,expected,stage);tic=time.monotonic();z=tables(rs,expected,stage);secs['tables']=time.monotonic()-tic
 save(stage.upper()+'_TABLES.json',z);(D/(stage.upper()+'_TABLES.md')).write_text(renderer(z,{a:'DESCRIPTIVE_PENDING_FINAL'for a in MACHINES if a in arms}));tim=dict(n=n,expected=expected,actual=dict(counts),seconds=time.monotonic()-started,components=dict(secs),drops=drops,source_drops=sum(d['type']=='SOURCE_NO24'for d in drops),no_value_drops=sum(d['type']=='NO_VALUE'for d in drops),attempted=i,balanced=dict(langs),reportn=reportn,orbits={str(k):v for k,v in orbit.items()},no_key_rejected=True)
 save(stage.upper()+'_TIMING.json',tim);return rs,z,tim
def power_z(ps,ls,nullcount):
 g=dict(within_CMm5={f:dict(inside=False)for f in ['R','J','M']},late_given_CMm5=dict(rate=0),scalar={f:dict(median=v)for f,v in dict(E8=.227,S2=66,J=111,M=12).items()},raw_bins=[dict(median=x)for x in [4,11,17,34,17]],Omega_two_sided_placement=1.,gap_total_two_sided_placement=1.)
 a='TWS_SB3L';z=dict(groups={a+'/all':g,a+'_NULL/all':dict(events=dict(CMm5=dict(k=nullcount)))},comparisons={})
 for b,p,l in zip(REFS+[a+'_NULL'],ps,ls):z['comparisons'][a+':'+b+'/all']=dict(CMm5=dict(p_R=float(p)),LATE5=dict(p_R=float(l)),LATE4=dict(p_R=float(l)))
 return z
def power(n=4096,nn=1536,reps=4000):
 clock('power_before',n=n,nulln=nn);old=state();st=copy.deepcopy(old);st.update(controls_done=True,failed_control=False,complete=True,powered=True,instrument=True,source_failed={},source_drop_fraction={},no_value_drop_fraction={},built={'TWS_SB3L':True,'TW_SB3L':True});seal(st);bounds=[]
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
   p=tail(w,d-w);actual=finalizer(power_z([p,0.,0.,0.],[1.]*4,0),'TWS_SB3L');assert(actual=='PARTIAL')==(p<.01)
   actual=finalizer(power_z([1.]*4,[p,0.,0.,0.],0),'TWS_SB3L');assert(actual=='LATE_FIT')==(p<.01)
  bounds.append([d,critical])
 rng=np.random.default_rng(780030000+n);out={}
 for name,rate,base_rates in [('PARTIAL',.015,[.0032,.0049,.0030,.0002]),('LATE_FIT',.15,[.06,.06,.06,.06])]:
  labs=collections.Counter()
  for rep in range(reps):
   ac=int(rng.binomial(n,rate));ps=[];nullcount=0
   for j,pb in enumerate(base_rates):
    m=nn if j==3 else n;anc=int(rng.hypergeometric(ac,n-ac,m))if j==3 else ac;both=int(rng.binomial(anc,pb));loss=int(rng.binomial(m-anc,pb));ps.append(tail(anc-both,loss))
    if j==3 and name=='PARTIAL':nullcount=both+loss
   z=power_z(ps if name=='PARTIAL'else[1.]*4,ps if name=='LATE_FIT'else[1.]*4,nullcount);labs[finalizer(z,'TWS_SB3L')]+=1
  k=sum(labs[x]for x in(['PARTIAL','CANDIDATE']if name=='PARTIAL'else['LATE_FIT']));out[name]=dict(n=n,nulln=nn,reps=reps,power=k/reps,exact95=interval(k,reps),labels=dict(labs),cell_rate=rate,reference_rates=base_rates)
 # The same primitive adapter is checked against serialized full row reduction.
 parity=[]
 for f in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
  if f['label']not in ['CANDIDATE','PARTIAL','LATE_FIT','NONE','NULL_REACHES']:continue
  rr=read(G/'fixtures'/(f['label']+'.json'));seal(f['state']);z=tables(rr,f['input_counts'],'fixture');d=primitives(z,'TWS_SB3L');ad=power_z(d['CMm5_p'],d['LATE5_p'],d['null_corners']);actual=finalizer(z,'TWS_SB3L');adapted=finalizer(ad,'TWS_SB3L');assert(actual in ['CANDIDATE','PARTIAL'])==(adapted in ['CANDIDATE','PARTIAL']);assert(actual=='LATE_FIT')==(adapted=='LATE_FIT');parity.append(dict(full=actual,adapter=adapted))
 seal(old);save('POWER_BOUNDARIES_'+str(n)+'.json',dict(minimum_favourable=7,boundaries=bounds,actual_finalizer=True,exhaustive_counts=True));z=dict(plans=out,powered=all(x['power']>=.8 for x in out.values()),adapter_parity=parity,scope='Independent reference coupling conditional on original success count; whole actual first-match finalizer. LATE_FIT gate concerns its paired part with other median/placement conditions supplied true.');save('POWER_'+str(n)+'.json',z);return z
def pilot():
 clock('stage3_before');assert state()['controls_done'];st=state();st['cohort_started']=True;seal(st)
 rs,z,tim=run('pilot',256,780100000,PRIMARY+['K0_W1','R_6_3_W2'],{a:64 for a in MACHINES});a,b=join(rs,'K0_W1','R_6_3_W2',True);runp=ptest([r['RUN5']for r in a],[r['RUN5']for r in b]);early=ptest([r['bins'][0]<=6 for r in b],[r['bins'][0]<=6 for r in a]);passed=runp['p_R']<.01 and early['p_R']<.01;save('INSTRUMENT.json',dict(passed=passed,RUN5=runp,bin1=early));st=state();st['instrument']=passed;seal(st)
 if not passed:checkpoint('stage3',instrument=False,status='INSTRUMENT_WEAK');return
 n=4096;nn=1536;reportn=1024;remaining=11700-clock('main_allocation_before')['awake_seconds'];components=tim['components'];source_cost=sum(v for k,v in components.items()if k.startswith('source_'))/256;codec=components['codec_key']/(256*len(PRIMARY+['K0_W1','R_6_3_W2']));counter=components['counter']/(256*7);nullcost=(components['null_channel']+components['counter_null'])/128;forecast=lambda n,nn,r:source_cost*n+(codec+counter)*(5*n+2*r)+nullcost*2*nn+60
 shrink=[]
 if forecast(n,nn,reportn)>remaining:reportn=512;shrink.append('report-only1024 to512')
 if forecast(n,nn,reportn)>remaining:n=3072;nn=1152;shrink.append('all primaries4096 to3072;nulls proportional')
 p=power(n,nn);st=state();st['powered']=p['powered'];seal(st);save('MAIN_ALLOCATION.json',dict(n=n,nulln=nn,reportn=reportn,shrink=shrink,forecast_seconds=forecast(n,nn,reportn),available_seconds=remaining,pilot_seconds=tim['seconds'],component_seconds=components,nominal_main_seconds=6600,borrow_unused_stages=True));checkpoint('stage3',instrument=passed,powered=p['powered'],allocation=read(D/'MAIN_ALLOCATION.json'))
def main():
 clock('stage4_before');assert state()['instrument'];a=read(D/'MAIN_ALLOCATION.json');rs,z,tim=run('main',a['n'],780200000,PRIMARY,{c:a['nulln']for c in MACHINES},a['reportn']);st=state();st['complete']=a['n']>=3072;den=tim['attempted'];st['source_drop_fraction']={c:tim['source_drops']/den for c in PRIMARY};st['no_value_drop_fraction']={c:tim['no_value_drops']/den for c in PRIMARY};seal(st);labs={c:finalizer(z,c)for c in MACHINES};save('VERDICT.json',dict(cells=labs,primitives={c:primitives(z,c)for c in MACHINES},ledger_hash=sha(D/'CONTROL_LEDGER.json'),lead_applies_weight_after_review=True));(D/'MAIN_TABLES.md').write_text(renderer(z,labs));checkpoint('stage4',n=a['n'],labels=labs,drops=len(tim['drops']))
 report(a)
def report(a):
 clock('report_before');folder=G/'report';folder.mkdir(exist_ok=True);n=a['reportn'];chosen=[];sources={};counts=collections.Counter();basekeys={r['trial']:r for r in rows(G/'main/keys/keys.jsonl')};accepted=[]
 for r in rows(G/'main/rows.jsonl'):
  if r['id']=='TW_SB3L':accepted.append((r['trial'],r['index']))
 chosen=accepted[:n];ts={t for t,i in chosen}
 for s in rows(G/'main/sources.jsonl'):
  if s['trial']in ts and s['text_kind']=='BX':sources[s['trial']]=s
 assert len(sources)==n
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf:
  for ii,(t,i)in enumerate(chosen):
   s=sources[t];independent_source(s);sf.write(canon(s)+'\n')
   for c in REPORT:
    k=make_key780(c,basekeys[t]['keys'],t);key_geometry(k,c);q=packet780(s,k,c,'report');r=measure780(q);rowcheck(r,'report');assert r['doubles']==0;pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[c]+=1
   if(ii+1)%64==0:pf.flush();rf.flush();clock('report_progress',accepted=ii+1)
 expected={c:n for c in REPORT};rr=list(rows(folder/'rows.jsonl'));z=tables(rr,expected,'report');save('REPORT_TABLES.json',z);save('REPORT_TIMING.json',dict(expected=expected,first_trials=chosen,zero_weight=True));(D/'REPORT_TABLES.md').write_text(renderer(z,{c:'REPORT_ONLY'for c in REPORT}));mainrows=list(rows(G/'main/rows.jsonl'));effects={}
 for c,b in [('TW_BX','TW_SB3L'),('TWS_BX','TW_BX')]:
  av,bv=join(rr+mainrows,c,b);effects[c+':'+b]={f:ptest([r[f]for r in av],[r[f]for r in bv])for f in ENDPOINTS}
 save('REPORT_EFFECTS.json',dict(zero_weight=True,comparisons=effects));checkpoint('report',n=n)
def rebuild(stage,empty):
 rs=list(rows(G/stage/'rows.jsonl'));expected=read(D/(stage.upper()+'_TIMING.json'))['expected'];z=tables(rs,expected,stage);assert canon(z)==canon(read(D/(stage.upper()+'_TABLES.json')));save(stage+'_tables.json',z,empty);return dict(stage=stage,input_counts=expected,canonical_hash=digest(z))
def replay(stage):
 folder=G/stage;rr=list(rows(folder/'rows.jsonl'));chosen=[];seen=set();langs=collections.Counter()
 for r in rr:
  if r['trial']in seen or langs[r['language']]>=4:continue
  seen.add(r['trial']);langs[r['language']]+=1;chosen.append((r['trial'],r['index']))
  if len(chosen)==8:break
 kk=keys780([dict(trial=t,index=i,A=len(S.book_for(i)['alphabet']))for t,i in chosen],G/('replay_'+stage+'_keys'));ts={t for t,i in chosen};sources={};out=[];current={}
 for s in rows(folder/'sources.jsonl'):
  if s['trial']not in ts:continue
  new=source780(s['trial'],s['index'],s['text_kind'],s['settling']);assert digest(new)==digest(s);sources[s['trial'],s['text_kind']]=new
 for q in rows(folder/'packets.jsonl'):
  if q['trial']not in ts:continue
  t=q['trial'];c=q['id']
  if not q['control']:
   s=sources[t,spec(c)];new=packet780(s,make_key780(c,kk[t]['keys'],t),c,stage);current[c]=new
  else:new=null780(current[c.removesuffix('_NULL')])
  assert digest(new)==digest(q),(stage,t,c);out.append(dict(trial=t,id=c,object_hash=digest(q)))
 return dict(trials=8,balanced=dict(langs),objects=out)
if __name__=='__main__':globals()[sys.argv[1]]()
