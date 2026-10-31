from common758 import *
MACHINES=['FRAME_PRODUCT_c32','K0','R_6_3'];PENALTIES=[.001,.01,.1,1.]
def fold(r):return(r['trial']//9)%2
def inner(r):return(r['trial']//18)%3
def inband(r,bands):return bands[r['machine']][0]<=r['events']<=bands[r['machine']][1]
def fit_allowed(rows):
 assert rows and all(fold(r)==0 and r['family']!='SITES'for r in rows),'test block penalty leakage'
 for r in rows:assert len(r['X'])==len(r['y'])==r['events']and all(len(x)==len(FEATURES)for x in r['X'])
def arrays(rows):
 X=np.array([x for r in rows for x in r['X']],float);y=np.array([y for r in rows for y in r['y']],float);w=np.array([1/r['events']/len(rows)for r in rows for _ in r['X']]);return X,y,w
def fit(rows,penalty):
 fit_allowed(rows);X,y,w=arrays(rows);mu=np.average(X,axis=0,weights=w);sd=np.sqrt(np.average((X-mu)**2,axis=0,weights=w));sd[sd<1e-10]=1;Z=(X-mu)/sd
 def fun(b):
  z=Z@b[1:]+b[0];d=w*(expit(z)-y);loss=float(w@ (np.logaddexp(0,z)-y*z)+penalty*(b[1:]@b[1:])/2);grad=np.r_[d.sum(),Z.T@d+penalty*b[1:]];return loss,grad
 b=np.zeros(len(FEATURES)+1);p=np.clip(w@y,1e-6,1-1e-6);b[0]=math.log(p/(1-p));opt=minimize(fun,b,jac=True,method='L-BFGS-B',options={'maxiter':400,'ftol':1e-11,'gtol':1e-7});assert opt.success or np.linalg.norm(opt.jac)<1e-4,opt.message
 return dict(mu=mu.tolist(),sd=sd.tolist(),coef=opt.x.tolist(),penalty=penalty,feature_names=FEATURES,train_uids=[r['uid']for r in rows],train_trials=sorted(set(r['trial']for r in rows)),optimization=dict(success=bool(opt.success),gradient=float(np.linalg.norm(opt.jac))))
def score(model,X):
 if not X:return np.array([])
 a=np.array(X,float);return expit((a-np.array(model['mu']))/np.array(model['sd'])@np.array(model['coef'][1:])+model['coef'][0])
def choose(rows):
 fit_allowed(rows);losses=[]
 for lam in PENALTIES:
  ls=[]
  for k in range(3):
   tr=[r for r in rows if inner(r)!=k];va=[r for r in rows if inner(r)==k]
   if not tr or not va:continue
   m=fit(tr,lam)
   for r in va:
    p=np.clip(score(m,r['X']),1e-10,1-1e-10);y=np.array(r['y']);ls.append(float(np.mean(-y*np.log(p)-(1-y)*np.log(1-p))))
  losses.append(dict(penalty=lam,loss=float(np.mean(ls))if ls else 1e6))
 best=min(losses,key=lambda z:(z['loss'],z['penalty']));m=fit(rows,best['penalty']);m['inner_losses']=losses;return m

def aucstats(low,high):
 n0,n1=len(low),len(high)
 if not n0 or not n1:return dict(auc=None,se=None,n_low=n0,n_high=n1)
 a=np.array(low);b=np.array(high);h=(b[:,None]>a[None,:])+.5*(b[:,None]==a[None,:]);val=float(h.mean());var=(np.var(h.mean(axis=1),ddof=1)/n1 if n1>1 else 0)+(np.var(h.mean(axis=0),ddof=1)/n0 if n0>1 else 0)
 return dict(auc=val,se=math.sqrt(var),n_low=n0,n_high=n1,se_method='DeLong independent-block SE; paired placements can correlate blocks')
def residual_interval(res):
 if not res:return[-1.,1.]
 a=sorted(res);n=len(a);lo=max(0,math.floor((n+1)*.025)-1);hi=min(n-1,math.ceil((n+1)*.975)-1);return[a[lo],a[hi]]
def interval(v,res):return[max(0.,v+res[0]),min(1.,v+res[1])]
def gate(rows,predictor='estimate'):
 low=[r[predictor]for r in rows if r['t']<=.35];high=[r[predictor]for r in rows if r['t']>=.60];a=aucstats(low,high)
 bias=float(np.median([r[predictor]-r['t']for r in rows]))if rows else None
 cov=float(np.mean([r[predictor+'_lower']<=r['t']<=r[predictor+'_upper']for r in rows]))if rows else None
 passed=bool(a['auc']is not None and a['auc']>=.80 and bias is not None and abs(bias)<=.10 and cov>=.85)
 return dict(**a,n=len(rows),median_error=bias,coverage=cov,pass_gate=passed,reason='PASS'if passed else'NO_LOW_HIGH_CONTRAST'if a['auc']is None else'THRESHOLD_FAILURE')
def decorated(r):
 z={k:v for k,v in r.items()if k not in('X','y','audit_events')};z.update(feature_names=FEATURES,fold=fold(r),fit_role='train'if fold(r)==0 else'test',coverage_role='other_machine_heldout',event_folds=[fold(r)]*r['events']);return z
