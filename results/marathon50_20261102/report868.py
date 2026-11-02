"""Actual reduction/decision/render path, shared by controls, pilot and main."""
from common868 import *
import numpy as np
from scipy.stats import binomtest,beta
FIELDS=['closures','closures_m','R','J','M','largest','S2','Omega','passages','noncommuting','triangle_agreements','triangle_failures']
def paired(a,b,field,direction=1):
 wins=sum(direction*(x[field]-y[field])>0 for x,y in zip(a,b));loss=sum(direction*(x[field]-y[field])<0 for x,y in zip(a,b));n=wins+loss
 return dict(wins=wins,losses=loss,ties=len(a)-n,p=float(binomtest(wins,n,.5,alternative='greater').pvalue)if n else 1.)
def summary(rows):
 out={}
 for arm in sorted({r['arm']for r in rows}):
  rs=[r for r in rows if r['arm']==arm];n=len(rs)
  z=dict(n=n,mean={f:float(np.mean([r[f]for r in rs]))for f in FIELDS if all(r[f]is not None for r in rs)},median={f:float(np.median([r[f]for r in rs]))for f in FIELDS if all(r[f]is not None for r in rs)},mean_gaps=np.asarray([r['gap_counts']for r in rs]).mean(axis=0).tolist(),median_gaps=np.median([r['gap_counts']for r in rs],axis=0).tolist(),mean_bins=np.asarray([r['bins']for r in rs]).mean(axis=0).tolist(),median_bins=np.median([r['bins']for r in rs],axis=0).tolist(),doubles=sum(r['doubles']for r in rs),inexact_closures=sum(not r['closures_exact']for r in rs),events={})
  for f in ['CMm5','LATE5','primary_joint']:
   k=sum(r[f]for r in rs);z['events'][f]=dict(k=k,n=n,rate=k/n,exact95=[float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.])
  if any('null' in r for r in rs):z['null_changed_mean']=float(np.mean([r['null']['changed']for r in rs]));z['null_free_mean']=float(np.mean([r['null']['free']for r in rs]))
  out[arm]=z
 return out

def reduce(rows,screen,stage,expected):
 arms=['QUARANTINE','I_ARC']if screen=='A'else['POTTS','UNIFORM']
 want={a:expected for a in arms+[a+'_NULL'for a in arms]};actual=dict(collections.Counter(r['arm']for r in rows));assert actual==want,(actual,want)
 assert len({(r['trial'],r['arm'])for r in rows})==len(rows)
 assert all(r['stage']==stage and r['recount_fields']==22 for r in rows)
 by={a:sorted([r for r in rows if r['arm']==a],key=lambda r:r['trial'])for a in want}
 for a in arms:assert [r['trial']for r in by[a]]==[r['trial']for r in by[a+'_NULL']]
 z=dict(screen=screen,stage=stage,groups=summary(rows),comparisons={})
 for a,b in [(arms[0],arms[1]),*[(a,a+'_NULL')for a in arms]]:
  z['comparisons'][a+':'+b]={f:paired(by[a],by[b],f)for f in ['primary_joint','CMm5','LATE5']}
  for k,ix,d in [('gap2_lower',0,-1),('gap4_higher',2,1)]:
   aa=[dict(v=r['gap_counts'][ix])for r in by[a]];bb=[dict(v=r['gap_counts'][ix])for r in by[b]];z['comparisons'][a+':'+b][k]=paired(aa,bb,'v',d)
 c=z['comparisons'][arms[0]+':'+arms[1]]
 z['pilot_pass']=c['gap2_lower']['p']<.01 and(screen=='A'or c['gap4_higher']['p']<.01)
 g=z['groups'][arms[0]];means=g['mean_gaps'];p=z['comparisons'][arms[0]+':'+arms[0]+'_NULL']['primary_joint']['p']
 z['descriptive_match']=bool(2<=means[0]<=8 and 18<=means[2]<=34 and 55<=g['mean']['closures']<=83 and g['events']['primary_joint']['rate']>=.10 and p<.01)
 z['weights_change']={'Unknown':0,'Context':0,'Letter-dependent':0}
 z['label']='CONDITIONAL_MATCH'if z['descriptive_match']else'NOTHING_FOR_JOINT_TARGET'
 return z

def render(z):
 lines=['|Arm|n|gap 2..12 means|closures mean|R median|S2 median|bins median|Omega median|CMm5|LATE5|joint|','|---|---:|---|---:|---:|---:|---|---:|---:|---:|---:|']
 for a,g in z['groups'].items():lines.append('|'+a+'|'+str(g['n'])+'|'+', '.join(f'{x:.2f}'for x in g['mean_gaps'])+'|'+f"{g['mean']['closures']:.2f}"+'|'+str(g['median']['R'])+'|'+str(g['median']['S2'])+'|'+str(g['median_bins'])+'|'+str(round(g['median'].get('Omega',0),4))+'|'+str(g['events']['CMm5']['k'])+'|'+str(g['events']['LATE5']['k'])+'|'+str(g['events']['primary_joint']['k'])+'|')
 return '\n'.join(lines)+'\n'
