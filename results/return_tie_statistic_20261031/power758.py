from model758 import *
def power(predictions,gates):
 tails={};rows=next(iter(predictions.values()));sim={}
 for m in MACHINES:
  v=predictions['machine/'+m+'/'+m];lo=[r['estimate']for r in v if r['t']<=.35];hi=[r['estimate']for r in v if r['t']>=.6];tails[m]=(float(np.quantile(lo,.975))if lo else 1.,float(np.quantile(hi,.025))if hi else 0.)
 for target in(.2,.5,.8):
  counts=collections.Counter();available={};err={}
  for key,v in predictions.items():
   near=sorted(v,key=lambda r:abs(r['t']-target))[:max(8,len(v)//4)];err[key]=[r['estimate']-r['t']for r in near]or[0.];available[key]=dict(n=len(near),true_share_range=[min(r['t']for r in near),max(r['t']for r in near)]if near else None)
  rr=rng('power',target)
  for k in range(1000):
   estimates={key:float(np.clip(target+rr.choice(err[key]),0,1))for key in predictions};bounds=[]
   for key,v in estimates.items():
    name,m=key.rsplit('/',1);bounds.append(interval(v,gates[name][m]['residual_interval']))
   e=dict(estimate=float(np.mean([estimates['machine/'+m+'/'+m]for m in MACHINES])),lower=min(x[0]for x in bounds),upper=max(x[1]for x in bounds),low_q975={m:tails[m][0]for m in MACHINES},high_q025={m:tails[m][1]for m in MACHINES})
   counts[finalizer(rows,e)['label']]+=1
  sim[str(target)]=dict(labels=dict(counts),draws=1000,heldout_residual_panel=available)
 save('POWER.json',dict(status='CONDITIONAL_SIMULATION',actual_finalizer=True,actual_sealed_gate_state=True,simulations=sim,method='Add heldout prediction residuals from nearest-quarter true-share rows to .2/.5/.8 for every heldout fit; machine-fit mean and widest union interval use the actual finalizer/control ledger. No new source or cipher draws. Missing local t support is printed, not inferred away.',AUC_standard_errors={name:{m:dict(n_low=g['n_low'],n_high=g['n_high'],auc=g['auc'],se=g['se'])for m,g in gs.items()}for name,gs in gates.items()}))
