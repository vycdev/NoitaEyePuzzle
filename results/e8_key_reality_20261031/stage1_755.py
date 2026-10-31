import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
def reliability():
 rows=readrows(PREV/'generated/rectangle_rows.jsonl');z={'754':{}}
 for l in LANGS:z['754'][l]={f:split_reliability(matrix(rows,l,f)) for f in ['E8','S2',*BINS,'J']}
 v=json.loads((ROOT/'results/source_key_variance_stratified_20261030/SUMMARY.json').read_text());z['679']={}
 for l in LANGS:z['679'][l]={f:split_reliability(np.array(v['strata'][l][f]['K0']['values'],float)) for f in ['E8','S2','J5','C5']}
 save('RELIABILITY.json',z);return rows
def calibrate(rows):
 clock('stage1_calibration_before');rng=np.random.default_rng(755900010);out={};bulk=[]
 for l in LANGS:
  a=matrix(rows,l,'E8');res=a-a.mean(0)-a.mean(1)[:,None]+a.mean();pool=res.ravel();pool=pool/np.std(pool)*math.sqrt(components(a)['signed']['interaction']);out[l]={}
  for sd in [0,.01,.02,.03,.05,'spike']:
   vals=[]
   for rep in range(500):
    b=rng.choice(pool,size=(32,128));eff=np.zeros(128)
    if sd=='spike':eff[0]=eff[64]=-.13
    else:eff=rng.normal(0,sd,128)
    b+=eff;ci=variance_interval(b,seed=755910000+rep,reps=199);vals.append(ci['SD95'][1]);bulk.append([l,str(sd),rep,ci])
   n=sum(v<.03 for v in vals);out[l][str(sd)]={'tables':500,'upper_below03':n,'rate':n/500,'upper_SD_quantiles':np.quantile(vals,[.025,.5,.975]).tolist(),'true_population_SD':math.sqrt(63)/64*.13 if sd=='spike' else sd}
   print('calibration',l,sd,n,flush=True)
 passed=all(out[l]['0.03']['rate']<=.075 and out[l]['0']['rate']>=.90 for l in LANGS)
 save('generated/calibration_tables.json',bulk);save('INTERVAL_CALIBRATION.json',dict(status='CALIBRATED' if passed else 'INTERVAL_UNCALIBRATED',calibrated=passed,languages=out,rule='each language: SD .03 upper<.03 <=7.5%; SD0 upper<.03 >=90%',residual_model='iid exchange of double-centered754 real residuals, variance restored for finite fitted projections; Gaussian key random effects; spike exactly2/128 at-.13',bootstrap=199,source_resampling='delete-one jackknife only, never with replacement',coverage_scope='conditional on this residual-exchange calibration; not a theorem for all source/key laws'))
 return passed
def pilot():
 clock('stage1_pilot_before');server=Server();rs=[];objects={'keys':{},'sources':{}};t=time.monotonic()
 try:
  for li,l in enumerate(LANGS):
   sq=sources(server,l,8,755010000+li*1000);kq=keys(server,l,16,755020000+li*1000)+keys(server,l,16,755022000+li*1000,'R_6_3');objects['sources'][l]=sq;objects['keys'][l]=kq
   for j,k in enumerate(kq):
    for i,s in enumerate(sq):r,q=packet(k,s,l,'pilot',j,i);rs.append(r)
  validate(rs,stage='pilot',shape=(32,8),arm=None)
 finally:server.close()
 elapsed=time.monotonic()-t;cis=[variance_interval(matrix(rs,l,'E8'),seed=755930000+li) for li,l in enumerate(LANGS)];v=sum(c['variance'] for c in cis)/2;se=math.sqrt(sum(c['se']**2 for c in cis))/2;bounds=[math.sqrt(max(0,v+x*1.959963984540054*se)) for x in [-1,1]]
 (G/'pilot_rows.jsonl').write_text(''.join(canon(r)+'\n' for r in rs));save('generated/pilot_objects.json',objects)
 sec=elapsed/len(rs);forecast={'stage2':8192*sec+15,'stage3':(2048+512+8)*4*2*sec+150,'stage4':(4096+4096+512)*sec+60,'stage5':60};shrink=forecast['stage3']>3300 or sum(forecast.values())>10000
 save('PILOT.json',dict(status='DONE',instrument=bounds[0]>.05,mixed_key_SD95=bounds,components=cis,packets=len(rs),seconds=elapsed,seconds_per_packet=sec,forecasts_seconds=forecast,shrink=shrink,screen_keys=1024 if shrink else 2048,selected=16 if shrink else 32))
 return bounds[0]>.05
if __name__=='__main__':
 clock('stage1_before');rows=reliability();cal=calibrate(rows);inst=pilot();ledger(interval_calibrated=cal,pilot_instrument=inst);clock('stage1_checkpoint')
