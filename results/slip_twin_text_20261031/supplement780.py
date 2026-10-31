print('780_SUPPLEMENT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stage1_780 import observations,cv
from runtime780 import *
def saved():
 clock('late_saved_balance_before');native();arms=['TWIN_ARC20','R_6_3_W2','K0_W1','K0_F1','PERIOD21_MIX'];seen=collections.Counter();data={a:[]for a in arms};agg={a:collections.defaultdict(lambda:[0,0])for a in arms+['TWIN_ARC20_NULL']};profile={a:collections.defaultdict(lambda:[0,0,0,0])for a in arms};pairs={a:collections.Counter()for a in arms};parent={};objects=[];geometry={}
 for q in rows(SAVED/'packets.jsonl'):
  a=q['id'];lang=q['language']
  if not q['control']and a in arms:parent[a]=q
  if a not in agg or seen[a,lang]>=128:continue
  qpt=q['pt']if not q['control']else parent[a.removesuffix('_NULL')]['pt'];b=sum(seen[a,l]for l in ['en','fi']);obs=observations(qpt,q['S'],b)
  if not q['control']:
   for o in obs:o[8]=seen[a,lang]%2
   data[a].extend(obs)
   for o in obs:
    g,d=o[:2];tie=o[6];ret=o[7];i,j,t=o[10:];v=profile[a][g];v[0]+=1;v[1]+=tie;v[2]+=ret if tie else 0;v[3]+=ret if not tie else 0;pairs[a][i,j,g,'opportunities']+=1;pairs[a][i,j,g,'tied']+=tie;pairs[a][i,j,g,'return']+=ret
   if a not in geometry:
    k=q['key'];support=set(k.get('geometry',{}).get('support_X',[])+k.get('geometry',{}).get('support_Y',[]));power=list(range(83));ex=[]
    for h in range(65):
     ex.append(dict(source_letter_age=h+4,common_drift_steps_after_commit=h,visible_support=sorted(set(power[x]for x in k['read'])&support),count=len(set(power[x]for x in k['read'])&support)));power=[k['S'][x]for x in power]
    geometry[a]=dict(bank=k['read'],support=sorted(support),delayed_geometry=ex,scope='First affected emission is source age4; C-only characteristic, not an exact cutoff under later swaps.')
  for o in obs:
   g,d=o[:2];bn=0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4;db='1-4'if d<=4 else'5-12'if d<=12 else'13+'
   agg[a][str(bn+1),db,str(o[6])][0]+=1;agg[a][str(bn+1),db,str(o[6])][1]+=o[7]
  seen[a,lang]+=1;objects.append(dict(trial=q['trial'],id=a,language=lang,object_hash=digest(q)))
  if all(seen[a,l]>=128 for a in agg for l in ['en','fi']):break
 assert all(seen[a,l]==128 for a in agg for l in ['en','fi'])
 kernels={a:{'/'.join(k):dict(n=v[0],returns=v[1],rate=v[1]/v[0],exact95=interval(v[1],v[0]))for k,v in sorted(ag.items())if v[0]}for a,ag in agg.items()};cvs={a:cv(data[a],17,32)for a in arms};best={a:min(cvs[a],key=lambda k:cvs[a][k]['log_loss'])for a in arms}
 save('SAVED_BALANCED_RECOUNT.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,balance='first128EN and128FI per cell; folds exactly64EN64FI',objects=objects,kernels=kernels,cross_validation=cvs,best=best,first256_difference='Initial stage1 used first256 stream objects, which are not exactly balanced after global source drops. This supplementary correction uses the777 compact receipt selection. Frozen before-draw projection remains untouched.',original_projection_unchanged=sha(D/'PROJECTIONS_FROZEN.json')))
 save('LAG_SOURCE_GEOMETRY.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,geometry=geometry,by_lag={a:{str(g):dict(opportunities=v[0],tied_supply_per_block=v[1]/256,tied_returns_per_block=v[2]/256,unequal_returns_per_block=v[3]/256,raw_mean=(v[2]+v[3])/256,tied_rate=v[2]/v[1]if v[1]else None)for g,v in sorted(profile[a].items())}for a in arms},pair_profile={a:[dict(i=i,j=j,lag=g,kind=k,count=v)for(i,j,g,k),v in sorted(pairs[a].items())if 17<=g<=32]for a in arms},interpretation='Drops must be decomposed into changing tie supply and conditional return probability; aggregate phase is tied to a mixture of fork clocks and source map geometry. C-only exposure has recurrent windows on the41-cycle, not an absorbing20-clock forgetting theorem.'))
 print('BALANCED_TOP',{a:kernels[a].get('4/13+/1')for a in agg},flush=True);print('BALANCED_CV',{a:{k:v['log_loss']for k,v in cvs[a].items()}for a in arms},flush=True);checkpoint('late_saved_balance',passed=True,zero_weight=True)
def fresh():
 clock('late_fresh_kernel_before');native();w=read(D/'SAVED_KERNEL.json')['selected_window'];window=0 if w=='total'else int(w);cells=PRIMARY+['TWS_SB3L_NULL','TW_SB3L_NULL'];seen=collections.Counter();parent={};agg={a:collections.defaultdict(lambda:[0,0])for a in cells};obj=[];orbit=collections.Counter()
 for q in rows(G/'main/packets.jsonl'):
  a=q['id'];lang=q['language']
  if not q['control']:
   parent[a]=q
   if a.startswith(('TW','TWS')):orbit[a,LAW.orbit(q['key'])]+=1
  if a not in cells or seen[a,lang]>=128:continue
  pt=q['pt']if not q['control']else parent[a.removesuffix('_NULL')]['pt'];obs=observations(pt,q['S'],0)
  for o in obs:
   g,d=o[:2];bn=0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4;db='1-4'if d<=4 else'5-12'if d<=12 else'13+';idx=1 if window==0 else [0,8,16,24,32].index(window)+1;recent=o[idx]
   for k in [(str(bn+1),'total',str(d),str(o[6])),(str(bn+1),'window'+str(window),str(recent),str(o[6]))]:agg[a][k][0]+=1;agg[a][k][1]+=o[7]
  seen[a,lang]+=1;obj.append(dict(trial=q['trial'],id=a,language=lang,object_hash=digest(q)))
 assert all(seen[a,l]==128 for a in cells for l in ['en','fi'])
 save('FRESH_KERNEL.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,blocks_per_cell=256,window=window,cells={a:{'/'.join(k):dict(n=v[0],returns=v[1],rate=v[1]/v[0],exact95=interval(v[1],v[0]))for k,v in ag.items()if v[0]}for a,ag in agg.items()},objects=obj,orbits_all_originals={str(k):v for k,v in orbit.items()},no_key_rejected=True))
 projection=read(D/'PROJECTIONS_FROZEN.json');z=read(D/'MAIN_TABLES.json');save('PROJECTION_SCORE.json',dict(role='LATE_DESCRIPTIVE',projection_hash=sha(D/'PROJECTIONS_FROZEN.json'),cells={a:dict(actual_mean_bins=[x['mean']for x in z['groups'][a+'/all']['raw_bins']],actual_median_bins=[x['median']for x in z['groups'][a+'/all']['raw_bins']],actual_S2=z['groups'][a+'/all']['scalar']['S2'],lead=projection['lead_arithmetic'],kernel=projection['kernel']['R_6_3_W2'if a=='R63_SB3L'else'TWIN_ARC20'])for a in ['TW_SB3L','TWS_SB3L','R63_SB3L']}));checkpoint('late_fresh_kernel',passed=True,zero_weight=True)
if __name__=='__main__':globals()[sys.argv[1]]()
