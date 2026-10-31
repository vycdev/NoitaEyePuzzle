print('772_COHORT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import reduce772 as V
def run(stage,indices,base,arms_for,null_n=0,folder_name=None):
 clock(stage+'_before',trials=len(indices),folder=folder_name or stage);native();folder=G/(folder_name or stage);folder.mkdir(exist_ok=True);assert not(folder/'rows.jsonl').exists()
 kk=keys([dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']))for i in indices],folder/'keys');tim=collections.Counter();counts=collections.Counter();start=time.monotonic()
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf:
  for z,i in enumerate(indices):
   t=base+i;ss={}
   for arm in arms_for(i):
    m,w,d,sh,mode=SPECS[arm];tag=(w,d,sh,mode)
    if tag not in ss:
     begin=time.monotonic();ss[tag]=source(t,i,arm);tim['source_'+canon(tag)]+=time.monotonic()-begin;sf.write(canon(ss[tag])+'\n')
    s=ss[tag];begin=time.monotonic();q=packet(s,key(arm,kk[t]['keys'],t),arm,stage);tim['codec']+=time.monotonic()-begin;begin=time.monotonic();r=V.measured(q);tim['counter']+=time.monotonic()-begin;assert r['doubles']==0,'NO_DOUBLE';pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[arm]+=1
    if arm=='R63_B3'and i<null_n:
     begin=time.monotonic();nq=null_packet(q);tim['null_channel']+=time.monotonic()-begin;begin=time.monotonic();nr=V.measured(nq);tim['null_counter']+=time.monotonic()-begin;assert nr['doubles']==0,'NO_DOUBLE';pf.write(canon(nq)+'\n');rf.write(canon(nr)+'\n');counts[nr['id']]+=1
   if(z+1)%32==0:rf.flush();pf.flush();sf.flush();clock(stage+'_progress',folder=folder.name,trials=z+1,last_index=i,counts=dict(counts),elapsed=time.monotonic()-start)
 receipt=dict(trials=len(indices),counts=dict(counts),seconds=time.monotonic()-start,components=dict(tim),own_cpu_seconds=time.process_time());save('TIMING.json',receipt,folder);clock(stage+'_complete',folder=folder.name,**{k:v for k,v in receipt.items()if k!='own_cpu_seconds'});return receipt
def power(n=6144,small_n=3072,reps=20000):
 """Independent-coupling planning census, actual finalizer per replicate; exact boundaries."""
 import scipy.stats as st
 rng=np.random.default_rng(772031000+n);real=state();seal(dict(real,powered=True,complete=True,source_failed=False,instrument=True));out={}
 boundary=[]
 for losses in range(51):
  for wins in range(81):
   p=tail(wins,losses);direct=sum(math.comb(wins+losses,k)for k in range(wins,wins+losses+1))/2**(wins+losses)if wins+losses else 1.
   assert abs(p-direct)<2e-14
   if p<.01 and(wins==0 or tail(wins-1,losses)>=.01):boundary.append(dict(losses=losses,minimum_wins=wins,p=p))
 assert tail(6,0)>=.01 and tail(7,0)<.01
 exhaustive=[]
 for nn in sorted({n,small_n}):
  for losses in range(nn+1):
   lo,hi=0,nn-losses+1
   while lo<hi:
    mid=(lo+hi)//2
    if mid<=nn-losses and tail(mid,losses)<.01:hi=mid
    else:lo=mid+1
   if lo>nn-losses:continue
   for wins in[lo-1,lo]:
    if wins<0:continue
    p=paired_counts([nn-wins-losses,losses,wins,0]);pp={'R63_B3:'+a:{'CM5':p,'CM5F':paired_counts([nn,0,0,0])}for a in['K0_W1','K0_F1','K0_B3','R63_B3_NULL']};zz=dict(pairs=pp,groups={'R63_B3_NULL':{'CM5':{'count':losses}}});actual=V.finalizer(zz);expected='BACK_CM5'if wins==lo else'NULL_REACHES'if losses else'BACK_UNRESOLVED';assert actual==expected,(nn,wins,losses,actual,expected)
   exhaustive.append([nn,losses,lo])
 save('POWER_BOUNDARIES_'+str(n)+'_'+str(small_n)+'.json',exhaustive,G)
 for rf in[.002,.001]:
  # Shared R outcome on every comparison; first-small and remaining strata are separate.
  data={}
  for part,size in[('small',small_n),('rest',n-small_n)]:
   rc=rng.multinomial(size,[rf,.005-rf,.995],size=reps);data[part]=rc
  paircounts={}
  for arm,rate in[('K0_W1',.0005),('K0_F1',.0005),('K0_B3',.0005),('R63_B3_NULL',.0002)]:
   vals={f:np.zeros((reps,4),dtype=np.int64)for f in['CM5','CM5F']}
   for part in['small','rest']if arm!='K0_B3'else['small']:
    rc=data[part];cc=[rng.binomial(rc[:,j],rate)for j in range(3)]
    # Control CM5F=CM5, conservative planning .05% for both K0 endpoints.
    vals['CM5']+=np.stack([rc[:,2]-cc[2],cc[2],rc[:,0]+rc[:,1]-cc[0]-cc[1],cc[0]+cc[1]],axis=1)
    vals['CM5F']+=np.stack([rc[:,1]+rc[:,2]-cc[1]-cc[2],cc[1]+cc[2],rc[:,0]-cc[0],cc[0]],axis=1)
   paircounts[arm]=vals
  labels=collections.Counter()
  for i in range(reps):
   pp={}
   for arm,val in paircounts.items():pp['R63_B3:'+arm]={f:paired_counts(val[f][i].tolist())for f in['CM5','CM5F']}
   c=paircounts['R63_B3_NULL']['CM5'][i];z=dict(pairs=pp,groups={'R63_B3_NULL':{'CM5':{'count':int(c[1]+c[3])}}});labels[V.finalizer(z)]+=1
  successes=labels['BACK_CM5']+labels['BACK_FULL'];out[str(rf)]=dict(reps=reps,labels=dict(labels),power_at_least_BACK_CM5=successes/reps,exact95=interval(successes,reps))
 seal(real);result=dict(n=n,small_n=small_n,planning=dict(R_CM5=.005,R_CM5F=[.002,.001],K0_CM5=.0005,K0_CM5F=.0005,null_CM5=.0002),coupling='independent outcomes, common R flags; shared first-small trials; controls CM5F=CM5 conservative',through_actual_finalizer=True,exhaustive_boundary_range=dict(losses=[0,50],wins=[0,80]),boundaries=boundary,minimum_favourable_discordances=7,scenarios=out,powered=out['0.002']['power_at_least_BACK_CM5']>=.8,BACK_FULL_warning='At .2%, about12 against3 full-corner hits may miss strict paired p<.01; four simultaneous contrasts further reduce power.')
 result['all_feasible_count_boundaries']=dict(matched_sizes=sorted({n,small_n}),losses_checked=sum(x+1 for x in sorted({n,small_n})),reachable_boundaries=len(exhaustive),both_sides_through_actual_finalizer=True,hash=digest(exhaustive),bulk='generated/POWER_BOUNDARIES_'+str(n)+'_'+str(small_n)+'.json')
 save('POWER_'+str(n)+'_'+str(small_n)+'.json',result);return result
def pilot():
 clock('stage3_before');assert state()['controls_done'];assert all(v['status']=='DONE'and(D/v['receipt']).exists()for v in read(D/'CONTROL_CHECKLIST.json')['controls']);save('PRECOHORT_SEAL.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cpp','.cjs']},ledger=sha(D/'CONTROL_LEDGER.json'),checklist=sha(D/'CONTROL_CHECKLIST.json'),before_first_cohort=True))
 run('pilot',list(range(256)),772100000,lambda i:[a for a in PRIMARY if not a.endswith('_NULL')],64)
 rs=list(rows(G/'pilot/rows.jsonl'));z=V.tables(rs,'pilot');save('PILOT_TABLES.json',z);(D/'PILOT_TABLES.md').write_text(V.renderer(z,'PILOT_DESCRIPTIVE'))
 a,b=V.join(rs,'K0_W1','R63_W2');runp=paired([r['RUN5']for r in a],[r['RUN5']for r in b]);binp=paired([r['gates']['bin1']for r in b],[r['gates']['bin1']for r in a]);ok=runp['p_R']<.01 and binp['p_R']<.01
 save('INSTRUMENT.json',dict(passed=ok,K0_W1_RUN5_over_R63_W2=runp,R63_W2_bin1_over_K0_W1=binp,no_other_gate=True));s=state();s['instrument']=ok;seal(s)
 if not ok:save('MAIN_STATUS.json',dict(status='NOT_RUN',reason='INSTRUMENT_WEAK'));checkpoint('stage3',instrument=False);return
 p=power();s=state();s['powered']=p['powered'];seal(s);save('POWER.json',p)
 t=read(G/'pilot/TIMING.json');tt=t['components'];alloc=dict(n=6144,small_n=3072,report_n=1024,null_n=6144,shrink=[])
 def forecast(a):
  orig=3*a['n']+2*a['small_n']+4*a['report_n'];counts={canon([2,3,False,'unfenced']):a['n'],canon([1,0,False,'unfenced']):a['n'],canon([1,0,False,'F4']):a['n'],canon([2,0,False,'unfenced']):a['small_n']}
  comp={k:tt['source_'+k]*v/256 for k,v in counts.items()};comp['report_source_estimate']=a['report_n']*4*sum(tt[k]for k in tt if k.startswith('source_'))/1024
  comp.update(codec=orig*tt['codec']/1280,counter=orig*tt['counter']/1280,null_channel=a['n']*tt['null_channel']/64,null_counter=a['n']*tt['null_counter']/64)
  return comp
 alloc.update(forecast_components=forecast(alloc));alloc['forecast_doubled_seconds']=2*sum(alloc['forecast_components'].values());save('MAIN_ALLOCATION.json',alloc);checkpoint('stage3',instrument=ok,powered=p['powered'],forecast=alloc['forecast_doubled_seconds'])
def worker():
 a=read(D/'MAIN_ALLOCATION.json');part=int(sys.argv[2]);stage=sys.argv[3]if len(sys.argv)>3 else'main';n=a['n']if stage=='main'else a['report_n'];indices=list(range(part,n,2))
 def arms(i):return['R63_B3','K0_W1','K0_F1']+(['R63_W2','K0_B3']if i<a['small_n']else[])if stage=='main'else REPORT
 run('main',indices,772200000,arms,a['null_n']if stage=='main'else 0,stage+str(part))
def assemble():
 a=read(D/'MAIN_ALLOCATION.json');out=G/'main';out.mkdir(exist_ok=True);allrs=[];counts=collections.Counter()
 # Row ordering is fixed by trial then cell, independent of completion order.
 files=[G/'main0',G/'main1']+[G/('report'+str(i))for i in range(2)if(G/('report'+str(i))/'rows.jsonl').exists()]
 for kind in['rows','sources','packets']:
  streams=[iter(rows(f/(kind+'.jsonl')))for f in files];heads=[next(st,None)for st in streams]
  with(out/(kind+'.jsonl')).open('w')as fp:
   while any(x is not None for x in heads):
    idx=min((j for j,x in enumerate(heads)if x is not None),key=lambda j:(heads[j]['trial'],j));v=heads[idx];fp.write(canon(v)+'\n');heads[idx]=next(streams[idx],None)
    if kind=='rows':allrs.append(v);counts[v['id']]+=1
 expected={x:a['n']for x in['R63_B3','K0_W1','K0_F1','R63_B3_NULL']};expected.update({x:a['small_n']for x in['K0_B3','R63_W2']});expected.update({x:a['report_n']for x in REPORT if a['report_n']})
 assert dict(counts)==expected,(dict(counts),expected);V.validate(allrs,'main');z=V.tables(allrs,'main');av,bv=V.join(allrs,'R63_B3','R63_W2');diff={f:sum(x['gates'][f]for x in av)/len(av)-sum(x['gates'][f]for x in bv)/len(bv)for f in['bin1','S2_band']};z['cost_paired_share_differences']=diff;z['cost_label']='COST_NONE'if all(abs(v)<=.03 for v in diff.values())else'COST_SOME';save('MAIN_TABLES.json',z)
 s=state();s['complete']=all(counts[k]>=3072 for k in['R63_B3','K0_W1','K0_F1','R63_B3_NULL']);seal(s);label=V.finalizer(z['decision']);save('FINAL_LABEL.json',dict(label=label,**V.auxiliary(z),scoreboard_for_lead_only={'BACK_FULL':[3,-2,-1],'BACK_CM5':[1,-1,0],'BACK_K0':[-2,2,0]}.get(label,[0,0,0])));save('COHORT_COUNTS.json',dict(expected=expected,actual=dict(counts)));(D/'MAIN_TABLES.md').write_text(V.renderer(z,label));checkpoint('stage4',label=label,counts=dict(counts))
if __name__=='__main__':globals()[sys.argv[1]]()
