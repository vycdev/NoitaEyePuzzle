print('771_POWER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from decision771 import *
from functools import lru_cache
def adapter(a,b,n,cell='WHOLE_L36_B210__K0'):
 v=D.paired(a[:len(b)],b);u=D.paired(a[:len(n)],n);zero=dict(p=1.,wins=0,losses=0,n=len(a))
 return dict(groups={cell+'_NULL/all':dict(events=dict(CM5=dict(count=sum(n))))},comparisons={cell+':BASELINE__K0/all':dict(events=dict(CM5=v,CM5F=zero)),cell+':'+cell+'_NULL/all':dict(events=dict(CM5=u,CM5F=zero))})
def run():
 n,nn,nb=3072,1536,2048;cell='WHOLE_L36_B210__K0';previous=state();control=copy.deepcopy(previous);control['powered']=True;seal(control)
 caps={m:dict(rate=p,baseline_n=nb,own_null_n=nn,expected_matched_null_corners=nn*p,necessary_favourable=7,own_null_necessary_test_cap=float(binom.sf(6,nn,p*(1-.0002))))for m,p in [('K0',.015),('R_6_3',.004)]};save('NECESSARY_POWER_CAP.json',dict(status='DONE',first_computed=True,cells=caps,meaning='At least7 favourable discordances are necessary for one-sided exact p<.01. Half-sized matched nulls retain only half of the original corners.'))
 boundaries=[]
 for d in range(0,n+1):
  w=int(binom.ppf(.99,d,.5))+1 if d else 1
  while w<=d and D.tail(w,d-w)>=.01:w+=1
  if w<=d:
   for ww,expected in [(w,True),(w-1,False)]:
    a=[True]*ww+[False]*(d-ww);b=[False]*ww+[True]*(d-ww);z=adapter(a,b,[False]*len(a));actual=finalizer(z,[cell])['cells'][cell];assert (actual=='CLEAN_CM5')==expected,(d,ww,actual)
  boundaries.append([d,w])
 save('POWER_BOUNDARIES.json',dict(status='PASS',discordances_tested=n+1,two_sides_of_each_reachable_exact_cut=True,sha256=digest(boundaries),first_favourable_count=7))
 rng=np.random.default_rng(771050000);labels={};reps=3000
 for machine,p in [('K0',.015),('R_6_3',.004)]:
  count=collections.Counter()
  for rep in range(reps):
   a=(rng.random(n)<p).tolist();b=(rng.random(nb)<.0002).tolist();nu=(rng.random(nn)<.0002).tolist();v=finalizer(adapter(a,b,nu),[cell]);count[v['cells'][cell]]+=1
  success=count['CLEAN_CM5']+count['FULL'];labels[machine]=dict(reps=reps,labels=dict(count),power=success/reps,exact95=D.interval(success,reps))
 powered=max(x['power']for x in labels.values())>=.80;previous['powered']=powered;seal(previous)
 save('POWER.json',dict(status='DONE',powered=powered,gate=.80,planning='Owner-selected winner-curse-halved WHOLE rates K0 .015, R63 .004, baseline/own-null .0002. Independent Bernoulli coupling; matched original positions shared between both tests.',per_machine=labels,necessary_caps=caps,n=n,null_n=nn,baseline_n=nb,through_actual_sealed_finalizer=True,scoreboard_rule='No FULL/CLEAN label possible above UNPOWERED if this gate fails; census still runs.'))
 return powered
def serialized_parity():
 from control771 import fixture_row
 rng=np.random.default_rng(771051000);out=[];cell='TILE_FIX__K0'
 for i in range(24):
  a=(rng.random(128)<.15).tolist();b=(rng.random(128)<.01).tolist();nu=(rng.random(64)<.01).tolist();rr=[]
  for t in range(128):
   x=fixture_row(t,cell,a[t],False);y=fixture_row(t,'BASELINE__K0',b[t],False);rr.extend([x,y])
   if t<64:u=fixture_row(t,cell+'_NULL',nu[t],False);u['parent_hash']=x['packet_hash'];rr.append(u)
  rr=json.loads(canon(rr));z=tables(rr,[cell],'fixture');ad=adapter(a,b,nu,cell)
  for other in ['BASELINE__K0',cell+'_NULL']:
   for f in ['CM5','CM5F']:
    key=cell+':'+other+'/all';assert z['comparisons'][key]['events'][f]['p']==ad['comparisons'][key]['events'][f]['p']
  assert finalizer(z,[cell])['cells']==finalizer(ad,[cell])['cells'];out.append(dict(rows_hash=digest(rr),table_hash=digest(z),label=finalizer(z,[cell])['cells']))
 save('POWER_SERIALIZED_PARITY.json',dict(status='PASS',epoch='logic_repair1',replicates=24,rows_per_replicate=320,comparisons='all paired CM5/CM5F probabilities and actual finalizer labels, coherent serialized full rows',receipts=out))
