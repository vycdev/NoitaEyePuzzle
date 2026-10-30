"""Independent expanded-observation consumer: scipy tied ranks, corrcoef, SVD spectrum."""
from base670 import *
import numpy as np
from scipy.stats import rankdata

def complete(X):
 n,d=X.shape;active=[];e=None;pr=None;rank=None;tol=None;status='TOO_SMALL_N';C=np.full((d,d),np.nan)
 if n>=2:
  A=rankdata(X,axis=0,method='average');A-=A.mean(0);norm=np.sqrt((A*A).sum(0));active=np.flatnonzero(norm>0).tolist()
  if active:
   A=A[:,active]/norm[active];K=np.clip(A.T@A,-1,1);C[np.ix_(active,active)]=K;e=np.linalg.svd(A,compute_uv=False)**2;e=np.sort(np.r_[np.zeros(max(0,len(active)-len(e))),e]);tol=max(n,len(active))*np.finfo(float).eps*e[-1];rank=int(sum(e>tol));pr=float(len(active)**2/np.sum(K*K));status='OK'
  else:e=np.array([]);rank=0;tol=0.;status='ALL_CONSTANT'
 return C,dict(n=n,active=[H[j] for j in active],eigenvalues=None if e is None else e.tolist(),participation_ratio=pr,rank=rank,tolerance=tol,status=status)

def matrix(X,w=None):
 X=np.asarray(X,float).reshape((-1,len(H)))
 if w is not None:X=np.repeat(X,np.asarray(w,int),axis=0)
 valid=~np.isnan(X);d=len(H);R=np.full((d,d),np.nan);N=np.zeros((d,d),int)
 if valid.all():
  C,sp=complete(X);return C,np.full((d,d),len(X),int),sp
 # Reuse each exact complete pair cohort, but rank with scipy, never production rank code.
 cohorts={}
 for i in range(d):
  for j in range(i,d):
   m=valid[:,i]&valid[:,j];key=m.tobytes();cohorts.setdefault(key,(m,[]))[1].append((i,j))
 for m,pairs in cohorts.values():
  n=int(m.sum());cols=sorted({i for p in pairs for i in p});sub=X[m][:,cols];C=np.full((len(cols),len(cols)),np.nan)
  if n>=2:
   A=rankdata(sub,axis=0,method='average');A-=A.mean(0);norm=np.sqrt((A*A).sum(0));active=norm>0;A[:,active]/=norm[active];C=A.T@A;C[~active,:]=np.nan;C[:,~active]=np.nan;C=np.clip(C,-1,1)
  ix={j:k for k,j in enumerate(cols)}
  for i,j in pairs:R[i,j]=R[j,i]=C[ix[i],ix[j]];N[i,j]=N[j,i]=n
 common=X[valid.all(1)];active=[];e=None;pr=None;rank=None;tol=None;status='TOO_SMALL_N'
 if len(common)>=2:
  active=[j for j in range(d) if len(np.unique(common[:,j]))>1]
  if active:
   A=rankdata(common[:,active],axis=0);A-=A.mean(0);A/=np.sqrt((A*A).sum(0));C=A.T@A;e=np.linalg.svd(A,compute_uv=False)**2;e=np.sort(np.r_[np.zeros(max(0,len(active)-len(e))),e]);tol=max(len(common),len(active))*np.finfo(float).eps*e[-1];rank=int(sum(e>tol));pr=float(len(active)**2/np.sum(C*C));status='OK'
  else:e=np.array([]);rank=0;tol=0.;status='ALL_CONSTANT'
 return R,N,dict(n=len(common),active=[H[j] for j in active],eigenvalues=None if e is None else e.tolist(),participation_ratio=pr,rank=rank,tolerance=tol,status=status)

def check_result(X,primary,w=None):
 R,N,sp=matrix(X,w);a,b,C,p=primary
 assert np.array_equal(N,b)
 assert np.allclose(R,a,atol=3e-12,rtol=1e-10,equal_nan=True),'rank/matrix disagreement'
 for k in ('n','active','status'):assert sp[k]==p[k],(k,sp[k],p[k])
 if sp['eigenvalues'] is not None:assert np.allclose(sp['eigenvalues'],p['eigenvalues'],atol=3e-11,rtol=1e-8)
 if sp['participation_ratio'] is not None:assert math.isclose(sp['participation_ratio'],p['participation_ratio'],abs_tol=2e-10)
 # SVD is used for independent spectral values; threshold-boundary rank checked separately.
 if sp['rank'] is not None:assert sp['rank']==p['rank'],(sp,p)
 return sp

def verified_artifacts(rs,where):
 """Read the actual JSON and Markdown outputs, verify all numbers independently."""
 z={};count=0
 for scope in SCOPES:
  obj=load(where/('MATRICES_'+scope.upper()+'.json'));assert obj['scope']==scope and obj['H_ORDER']==list(H);z[scope]=obj['arms'];assert list(z[scope])==sorted(ARMS)
  for arm in ARMS:
   for subset in SUBSETS:
    vv=[r for r in rs if r['id']==arm and (scope=='all' or r['language']==scope) and (subset=='overall' or r['group_corner'])];X=np.asarray([[np.nan if r[f] is None else np.inf if r[f]=='INF' else r[f] for f in H] for r in vv],float).reshape((-1,16));R,N,sp=matrix(X);saved=z[scope][arm][subset];assert saved['n']==len(vv) and np.array_equal(N,saved['pairwise_N']);stored=np.array([[np.nan if v is None else v for v in row] for row in saved['pairwise_rho']]);assert np.allclose(R,stored,atol=3e-12,rtol=1e-10,equal_nan=True)
    for k in ('n','active','status','rank'):assert saved['spectrum'][k]==sp[k],(scope,arm,subset,k)
    if sp['eigenvalues'] is not None:assert np.allclose(saved['spectrum']['eigenvalues'],sp['eigenvalues'],atol=3e-11,rtol=1e-8)
    if sp['participation_ratio'] is not None:assert math.isclose(saved['spectrum']['participation_ratio'],sp['participation_ratio'],abs_tol=2e-10)
    common=X[~np.isnan(X).any(1)];C,cs=complete(common);stored=np.array([[np.nan if v is None else v for v in row] for row in saved['complete_rho']]);assert np.allclose(C,stored,atol=3e-12,rtol=1e-10,equal_nan=True)
    for j,f in enumerate(H):
     x=X[:,j];defined=x[~np.isnan(x)];cnt=collections.Counter(defined.tolist());a=saved['features'][f];assert a['null']==int(np.isnan(x).sum()) and a['infinite']==int(np.isposinf(x).sum()) and a['distinct']==len(cnt) and a['tie_pairs']==sum(v*(v-1)//2 for v in cnt.values());assert a['n']==len(X) and a['defined']==len(defined) and a['max_tie']==max(cnt.values(),default=0) and a['tied_observations']==sum(n for n in cnt.values() if n>1);assert a['status']==('ABSENT' if not len(defined) else 'TOO_SMALL_N' if len(defined)<2 else 'CONSTANT' if len(cnt)==1 else 'VARIABLE')
    ids=[H.index(f) for f in sp['active']];assert np.allclose(C[np.ix_(ids,ids)],np.asarray(saved['complete_active_rho']).reshape((len(ids),len(ids))),atol=3e-12)
    for i in range(16):
     for j in range(16):
      mass=saved['pairwise_masses'];assert mass['excluded_due_to_any_null'][i][j]==len(X)-N[i,j] and mass['left_infinite_among_pair_defined'][i][j]==int(np.sum(np.isposinf(X[:,i])&~np.isnan(X[:,j]))) and mass['both_infinite'][i][j]==int(np.sum(np.isposinf(X[:,i])&np.isposinf(X[:,j])))
      ok=~(np.isnan(X[:,i])|np.isnan(X[:,j]));left=len(set(X[ok,i].tolist()));right=len(set(X[ok,j].tolist()));status='NO_DEFINED_PAIRS' if not N[i,j] else 'TOO_SMALL_N' if N[i,j]<2 else 'CONSTANT_BOTH' if left==right==1 else 'CONSTANT_LEFT' if left==1 else 'CONSTANT_RIGHT' if right==1 else 'OK';assert saved['pairwise_status'][i][j]==status
    count+=1
   a=z[scope][arm];delta=np.asarray([[np.nan if v is None else v for v in row] for row in a['corner_minus_overall_rho']]);corner=np.asarray([[np.nan if v is None else v for v in row] for row in a['corner']['pairwise_rho']]);overall=np.asarray([[np.nan if v is None else v for v in row] for row in a['overall']['pairwise_rho']]);assert np.allclose(delta,corner-overall,equal_nan=True)
 # An independent formatting consumer reconstructs the real Markdown from validated JSON.
 fmt=lambda x:'undefined' if x is None else str(x) if isinstance(x,(int,str)) else f'{x:.6g}'
 lines=['# Synthetic H dependence','', '|Scope|Arm|Overall N|Corner N|Complete corner N|Active H|Rank|PR|Status|','|---|---|---:|---:|---:|---:|---:|---:|---|']
 for scope in SCOPES:
  for arm in ARMS:
   q=z[scope][arm];sp=q['corner']['spectrum'];lines.append('|'+ '|'.join(map(fmt,[scope,arm,q['overall']['n'],q['corner']['n'],sp['n'],sp['available_features'],sp['rank'],sp['participation_ratio'],sp['status']]))+'|')
 for scope in SCOPES:
  for arm in ARMS:
   for subset in SUBSETS:
    q=z[scope][arm][subset];lines.extend(['',f'## {scope} {arm} {subset}: N={q["n"]}','','Pairwise-complete Spearman coefficients (N matrix in JSON); no spectral interpretation.','', '|Feature|'+'|'.join(H)+'|','|---|'+'|'.join(['---:']*16)+'|'])
    for f,row in zip(H,q['pairwise_rho']):lines.append('|'+f+'|'+'|'.join(map(fmt,row))+'|')
    lines.extend(['','Complete-defined spectrum: '+canonical(q['spectrum']),''])
 assert ('\n'.join(lines).rstrip()+'\n')==(where/'MATRICES.md').read_text(),'Markdown mutant'
 return count
