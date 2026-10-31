from model758 import *
def auc_boot(predictions):
 out={}
 for key,rows in predictions.items():
  groups=collections.defaultdict(list)
  for r in rows:groups[r['trial']].append(r)
  keys=sorted(groups);rr=rng('auc_boot',key);vals={k:[]for k in('estimate','cluster_share')}
  for j in range(512):
   vv=[r for t in rr.choices(keys,k=len(keys))for r in groups[t]]if keys else[]
   for p in vals:
    a=aucstats([r[p]for r in vv if r['t']<=.35],[r[p]for r in vv if r['t']>=.60])['auc']
    if a is not None:vals[p].append(a)
  out[key]={p:dict(valid=len(v),draws=512,whole_trial_bootstrap_se=float(np.std(v,ddof=1))if len(v)>1 else None,central95=np.quantile(v,[.025,.975]).tolist()if v else None)for p,v in vals.items()}
 save('AUC_TRIAL_STANDARD_ERRORS.json',dict(status='DESCRIPTIVE',units='Resample whole trial, retain paired placement cells and all events;512 draws per heldout fit',fits=out))
