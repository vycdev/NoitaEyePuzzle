"""Fixed categorical comparison for singleton independent groups; no automatic input access."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json, itertools, math
import numpy as np
from scipy.special import expit
from scipy.stats import rankdata
import pilot
NAMES=('flatness','b','bc','T_b','T_bc','EW_b','S2','C6','E8','F_early','F_late','log_rate_slope','R_early_over_R_flat','passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
def metrics(y,score):
 if len(set(y))<2:return {'BA':None,'AUC':None}
 pred=score>=.5;n0=(y==0).sum();n1=(y==1).sum()
 return {'BA':float((pred[y==1].mean()+(~pred[y==0]).mean())/2),'AUC':float((rankdata(score)[y==1].sum()-n1*(n1+1)/2)/(n0*n1))}
def histfit(z,y,columns):
 k=5 if len(columns)==1 else 25
 cells=z[:,columns[0]] if len(columns)==1 else z[:,columns[0]]*5+z[:,columns[1]]
 return np.array([(np.bincount(cells[y==c],minlength=k)+1)/((y==c).sum()+k) for c in (0,1)])
def histpredict(z,columns,fit):
 cells=z[:,columns[0]] if len(columns)==1 else z[:,columns[0]]*5+z[:,columns[1]]
 return fit[1,cells]/(fit[0,cells]+fit[1,cells])
def nbpredict(train,y,test,columns):
 logodds=np.zeros(len(test))
 for j in columns:
  p=histfit(train,y,(j,));logodds+=np.log(p[1,test[:,j]])-np.log(p[0,test[:,j]])
 return expit(logodds)
def finalizer(ok,exchangeable,capability):
 if not ok:return 'DISCREPANCY'
 if not capability:return 'CAPABILITY_STOP'
 if not exchangeable:return 'EXCHANGEABILITY_STOP'
 return 'PASS'
def evaluate(dev,dy,test,ty,blocks,groups_dev,groups_test,seed=211000000,nperm=999,nboot=999):
 dev=np.asarray(dev,float);test=np.asarray(test,float);dy=np.asarray(dy,int);ty=np.asarray(ty,int);blocks=np.asarray(blocks);gd=list(groups_dev);gt=list(groups_test)
 if dev.shape!=(len(dy),19) or test.shape!=(len(ty),19):raise ValueError('19 features required')
 if set(dy)!={0,1} or set(ty)!={0,1}:raise ValueError('both classes required')
 if len(set(gd))!=len(gd) or len(set(gt))!=len(gt):raise ValueError('non-singleton groups require a different predeclared permutation law')
 if set(gd)&set(gt):raise ValueError('group leakage')
 if not any(len(set(ty[blocks==b]))==2 for b in set(blocks)):raise ValueError('no exchangeable mixed-class block')
 cut=pilot.cuts(dev);zd=pilot.bins(dev,cut);zt=pilot.bins(test,cut);ed=pilot.encode(zd);et=pilot.encode(zt)
 devba,j=pilot.choose(ed,dy); chosen=pilot.MENU[j];fit=histfit(zd,dy,chosen)
 scores={'selected':histpredict(zt,chosen,fit),'S2':histpredict(zt,(6,),histfit(zd,dy,(6,))),'all_except_S2':nbpredict(zd,dy,zt,[i for i in range(19) if i!=6])}
 rng=np.random.default_rng(seed);perms=[]
 for _ in range(nperm):
  p=np.arange(len(ty))
  for b in sorted(set(blocks)):
   ids=np.flatnonzero(blocks==b);p[ids]=rng.permutation(ids)
  perms.append(p)
 obs,mx=pilot.statistics(et,ty,perms)
 tables=[]
 for k,cols in enumerate(pilot.MENU):
  width=5 if len(cols)==1 else 25
  table=np.array([np.bincount(et[ty==c,k],minlength=width) for c in (0,1)])
  tables.append({'features':[NAMES[x] for x in cols],'table':table.tolist(),'chi2':float(obs[k]),'cramers_v':float(np.sqrt(obs[k]/len(ty))),'p_max':float((1+np.count_nonzero(mx>=obs[k]-1e-12))/(nperm+1))})
 support=[]
 for c in (0,1):
  v=dev[dy==c,6];v=v[~np.isnan(v)]
  if len(v)==0:support=[];break
  support.append(np.quantile(v,[.025,.975],method='inverted_cdf'))
 bounds=[float(max(a[0] for a in support)),float(min(a[1] for a in support))] if len(support)==2 else [None,None]
 keep=np.isfinite(test[:,6])&(test[:,6]>=bounds[0])&(test[:,6]<=bounds[1]) if bounds[0] is not None else np.zeros(len(ty),bool)
 boots={k:[] for k in ('selected_minus_S2_BA','all_except_S2_minus_S2_BA','selected_minus_S2_AUC','all_except_S2_minus_S2_AUC')}
 # Resampling groups within observed family/block strata keeps family counts fixed.
 strata=[np.flatnonzero((blocks==b)&(ty==c)) for b in sorted(set(blocks)) for c in (0,1)]
 for _ in range(nboot):
  ids=np.concatenate([rng.choice(v,size=len(v),replace=True) for v in strata if len(v)])
  bm={k:metrics(ty[ids],s[ids]) for k,s in scores.items()}
  for name in ('selected','all_except_S2'):
   for metric in ('BA','AUC'):boots[f'{name}_minus_S2_{metric}'].append(bm[name][metric]-bm['S2'][metric])
 intervals={k:[float(x) for x in np.quantile(v,[.025,.975])] for k,v in boots.items()}
 return {'selected_features':[NAMES[x] for x in chosen],'development_leave_group_out_BA':devba,'test_n':len(ty),'test_class_counts':[int((ty==c).sum()) for c in (0,1)],'metrics':{k:metrics(ty,s) for k,s in scores.items()},'support':{'development_intersection':bounds,'test_n':int(keep.sum()),'class_counts':[int(((ty==c)&keep).sum()) for c in (0,1)],'metrics':{k:metrics(ty[keep],s[keep]) for k,s in scores.items()}},'bootstrap_intervals':intervals,'tables':tables,'permutation_maxima':mx.tolist(),'predictions':{k:v.tolist() for k,v in scores.items()},'cutpoints':[x.tolist() for x in cut], 'permutation_floor':1/(nperm+1)}
def export(path,obj):
 with open(path,'w') as f:json.dump(obj,f,indent=2,allow_nan=True);f.write('\n')
