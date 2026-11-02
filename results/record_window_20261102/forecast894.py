from source894 import *
def census_setting(sp,tag):
 clock('forecast_setting_before',setting=sp['id']);tic=time.monotonic();records=[]
 tab=read(ROOT/'results/threaded_ancestry_20261102/YIELD.json')['pooled_table'];sims={m:[] for m in MACHINES};maps=[]
 with (G/('forecast_'+sp['id']+'.jsonl')).open('w') as f:
  for i in range(64):
   s=source(sp['id'],seed('forecast',tag,sp['id'],i),i);z=depths(s['pt']);mr=maprow(s);maps.append(mr['MAPW']);records.append(dict(index=i,depth=z,MAPW=mr['MAPW'],attempts=s['attempts'],source_hash=digest(s['pt'])))
   f.write(canon(s)+'\n')
   for m in MACHINES:
    rng=np.random.default_rng(seed('forecast-simulation',tag,sp['id'],i,m));out=np.zeros((512,5),dtype=int)
    for b in range(5):
     for d in range(6):out[:,b]+=rng.binomial(z[b][d],tab[m][b][d]['rate'],512)
    s2=out[:,:4].sum(axis=1);late=(s2>=45)&(s2<=95)&(out[:,0]<=6)&(out[:,1]>=8)&(out[:,2]<=24)&(out[:,3]>=28)&(out[:,4]<=24)
    sims[m].append(dict(bins=out,S2=s2,late=late,joint=late&mr['MAPW']))
 deep=[statistics.mean(sum(r['depth'][b][4:]) for r in records) for b in range(5)];machines={}
 for m in MACHINES:
  v=sims[m];bins=np.concatenate([x['bins']for x in v]);s2=np.concatenate([x['S2']for x in v]);late=np.concatenate([x['late']for x in v]);joint=np.concatenate([x['joint']for x in v]);fl=floor(sum(maps),64,m)
  clauses={'S2>=45':float(np.mean(s2>=45)),'S2<=95':float(np.mean(s2<=95)),'bin0<=6':float(np.mean(bins[:,0]<=6)),'bin1>=8':float(np.mean(bins[:,1]>=8)),'bin2<=24':float(np.mean(bins[:,2]<=24)),'bin3>=28':float(np.mean(bins[:,3]>=28)),'bin4<=24':float(np.mean(bins[:,4]<=24))}
  machines[m]=dict(S2_median=float(np.median(s2)),S2_mean=float(np.mean(s2)),bins=np.median(bins,axis=0).tolist(),bin_means=np.mean(bins,axis=0).tolist(),LATE5=float(np.mean(late)),joint=float(np.mean(joint)),joint_floor=fl,gate=bool(np.mean(joint)>=fl),clauses=clauses,simulated_packets=len(s2))
 out=dict(setting=sp,n=64,MAPW=sum(maps),deep4plus=deep,machines=machines,kept=any(x['gate']for x in machines.values()),source_attempts=sum(r['attempts']for r in records),seconds=time.monotonic()-tic)
 write(G/('forecast_records_'+sp['id']+'.json'),records);checkpoint('forecast_'+sp['id']+'_complete',seconds=out['seconds'],kept=out['kept']);return out
if __name__=='__main__':
 clock('stage1_before');tic=time.monotonic();out={}
 for sp in SETTINGS:
  if sp['law']=='RW_OFFSET':continue
  out[sp['id']]=census_setting(sp,'initial');write(D/'FORECAST.json',dict(settings=out))
 failed=[law for law in ['RW_HEADER','RW_DRIFT']if not any(v['kept']for v in out.values()if v['setting']['law']==law)]
 if failed:
  for sp in SETTINGS:
   if sp['law']=='RW_OFFSET':out[sp['id']]=census_setting(sp,'spare');write(D/'FORECAST.json',dict(settings=out))
 kept=[k for k,v in out.items()if v['kept']];best={law:max([k for k,v in out.items()if v['setting']['law']==law],key=lambda k:(max(z['joint']/z['joint_floor']for z in out[k]['machines'].values()),k))for law in sorted({v['setting']['law']for v in out.values()})}
 write(D/'FORECAST.json',dict(settings=out,kept=kept,best_per_law=best,spare_activated_by=failed,NOT_REACHABLE=not bool(kept),grid_size=18,grid_payment_bits=math.log2(18),seconds=time.monotonic()-tic,method='512 independent Bernoulli simulations per64 source plants per machine using885 frozen table'))
 checkpoint('stage1_complete',kept=kept,best_per_law=best,seconds=time.monotonic()-tic)
