"""Production weighted tied-rank, correlation, spectrum and serialized report consumers."""
from base670 import *
import numpy as np

def numeric(x):
 if x is None:return np.nan
 if x=='INF':return np.inf
 if isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x):return float(x)
 raise ValueError('invalid feature '+str(x))

def midrank(x,w):
 order=np.argsort(x,kind='stable');xs=x[order];ws=w[order];start=np.r_[True,xs[1:]!=xs[:-1]];codes=np.cumsum(start)-1;mass=np.bincount(codes,weights=ws);values=np.cumsum(mass)-mass/2+.5;r=np.empty(len(x));r[order]=values[codes];return r

def binned_rank(code,w):
 mass=np.bincount(code,weights=w);return (np.cumsum(mass)-mass/2+.5)[code]

def gram(X,w):
 n=int(w.sum());d=X.shape[1]
 if n<2:return np.full((d,d),np.nan),np.zeros(d,bool)
 R=np.column_stack([midrank(X[:,j],w) for j in range(d)]);R-=np.sum(R*w[:,None],axis=0)/n
 norm=np.sqrt(np.sum(R*R*w[:,None],axis=0));active=norm>0;Z=np.zeros_like(R);Z[:,active]=R[:,active]/norm[active];C=Z.T@(Z*w[:,None]);C[~active,:]=np.nan;C[:,~active]=np.nan;C=np.clip(C,-1,1)
 return C,active

def spectrum(C,active,n):
 ids=np.flatnonzero(active);out=dict(n=int(n),available_features=len(ids),active=[H[i] for i in ids],dropped_constants=[H[i] for i in range(len(H)) if not active[i]] if n>=2 else [],status='OK')
 if n<2:out.update(status='TOO_SMALL_N',eigenvalues=None,rank=None,tolerance=None,participation_ratio=None);return out
 if not len(ids):out.update(status='ALL_CONSTANT',eigenvalues=[],rank=0,tolerance=0.,participation_ratio=None);return out
 A=C[np.ix_(ids,ids)];e=np.linalg.eigvalsh(A);tol=max(n,len(ids))*np.finfo(float).eps*max(float(e[-1]),0.);assert e[0]>=-max(tol,1e-12),('nonPSD common',e.tolist());pr=float(np.trace(A)**2/np.sum(A*A));out.update(eigenvalues=e.tolist(),rank=int(sum(e>tol)),tolerance=tol,participation_ratio=pr);return out

class Plan:
 def __init__(self,X):
  self.X=np.asarray(X,float).reshape((-1,len(H)));self.groups={};self.codes={}
  valid=~np.isnan(self.X)
  for i in range(len(H)):
   for j in range(i,len(H)):
    mask=valid[:,i]&valid[:,j];key=mask.tobytes()
    if key not in self.groups:self.groups[key]=[mask,[]]
    self.groups[key][1].append((i,j))
  self.complete=valid.all(1)
  for key,(mask,pairs) in self.groups.items():
   cols=sorted({k for ij in pairs for k in ij});sub=self.X[mask][:,cols];self.groups[key]=(mask,pairs,cols,sub)
   for k,j in enumerate(cols):
    _,code=np.unique(sub[:,k],return_inverse=True);self.codes[key,j]=code
  self.ck=self.complete.tobytes()
  if self.ck not in self.groups:
   self.groups[self.ck]=(self.complete,[],list(range(len(H))),self.X[self.complete])
   for j in range(len(H)):
    _,code=np.unique(self.X[self.complete,j],return_inverse=True);self.codes[self.ck,j]=code
 def calc(self,w=None):
  w=np.ones(len(self.X),int) if w is None else np.asarray(w);pair=np.full((len(H),len(H)),np.nan);N=np.zeros((len(H),len(H)),int);common=None;active=None;ncomplete=int(w[self.complete].sum())
  for key,(mask,pairs,cols,sub) in self.groups.items():
   ww=w[mask];n=int(ww.sum());M=np.full((len(cols),len(cols)),np.nan);act=np.zeros(len(cols),bool)
   if n>=2:
    R=np.zeros((len(ww),len(cols)))
    for k,j in enumerate(cols):
     code=self.codes[key,j];R[:,k]=binned_rank(code,ww)-(n+1)/2
    norms=np.sqrt(np.sum(ww[:,None]*R*R,axis=0));act=norms>0;Z=np.zeros_like(R);Z[:,act]=R[:,act]/norms[act];M=Z.T@(Z*ww[:,None]);M[~act,:]=np.nan;M[:,~act]=np.nan;M=np.clip(M,-1,1)
   mapping={j:k for k,j in enumerate(cols)}
   for i,j in pairs:pair[i,j]=pair[j,i]=M[mapping[i],mapping[j]];N[i,j]=N[j,i]=n
   if key==self.ck:
    # Complete case has all columns valid, even if no off-diagonal pair uniquely uses it.
    if len(cols)!=len(H):
     M,act=gram(self.X[self.complete],ww)
    common=M;active=act
  assert common is not None
  return pair,N,common,spectrum(common,active,ncomplete)

def aslist(X):return [[None if np.isnan(v) else float(v) for v in row] for row in X]
def summarize(X):
 plan=Plan(X);pair,N,C,sp=plan.calc();features={}
 for j,f in enumerate(H):
  x=plan.X[:,j];v=x[~np.isnan(x)];cnt=collections.Counter(v);m=len(v);features[f]=dict(n=len(x),defined=m,null=len(x)-m,infinite=int(np.isposinf(v).sum()),distinct=len(cnt),tied_observations=sum(n for n in cnt.values() if n>1),tie_pairs=sum(n*(n-1)//2 for n in cnt.values()),max_tie=max(cnt.values(),default=0),status='ABSENT' if not m else 'TOO_SMALL_N' if m<2 else 'CONSTANT' if len(cnt)==1 else 'VARIABLE')
 valid=~np.isnan(plan.X);inf=np.isposinf(plan.X);nn=len(plan.X);left_inf=np.zeros((16,16),int);both_inf=np.zeros((16,16),int);pair_status=[]
 for i in range(16):
  statuses=[]
  for j in range(16):
   left_inf[i,j]=int(np.sum(inf[:,i]&valid[:,j]));both_inf[i,j]=int(np.sum(inf[:,i]&inf[:,j]));mask=valid[:,i]&valid[:,j];left=len(np.unique(plan.X[mask,i]));right=len(np.unique(plan.X[mask,j]));statuses.append('NO_DEFINED_PAIRS' if not N[i,j] else 'TOO_SMALL_N' if N[i,j]<2 else 'CONSTANT_BOTH' if left==right==1 else 'CONSTANT_LEFT' if left==1 else 'CONSTANT_RIGHT' if right==1 else 'OK')
  pair_status.append(statuses)
 active=[H.index(f) for f in sp['active']]
 masses=dict(excluded_due_to_any_null=(nn-N).tolist(),left_null=np.repeat((~valid).sum(0)[:,None],16,axis=1).tolist(),right_null=np.repeat((~valid).sum(0)[None,:],16,axis=0).tolist(),left_infinite_among_pair_defined=left_inf.tolist(),right_infinite_among_pair_defined=left_inf.T.tolist(),both_infinite=both_inf.tolist())
 return dict(n=len(X),features=features,pairwise_rho=aslist(pair),pairwise_N=N.tolist(),pairwise_status=pair_status,pairwise_masses=masses,complete_rho=aslist(C),complete_active_rho=aslist(C[np.ix_(active,active)]),spectrum=sp)

def validate_rows(rs,expected=None):
 ids=[ident(r) for r in rs];assert len(set(ids))==len(ids),'row alignment duplicate'
 for r in rs:
  assert r['id'] in ARMS and r['language'] in ('en','fi')
  assert list(r['H_ORDER'])==list(H),'feature order swap'
  assert all(f in r for f in H),'absent schema'
  for f in H:numeric(r[f])
 if expected is not None:
  assert ids==[ident(r) for r in expected],'row alignment/order or arm swap'
  for a,b in zip(rs,expected):
   assert a['language']==b['language'] and bookid(a)==bookid(b) and a['group_corner']==b['group_corner']
   compare(a,b,H)
 return rs

def groups(rs):
 out=[]
 for scope in SCOPES:
  for arm in ARMS:
   v=[r for r in rs if r['id']==arm and (scope=='all' or r['language']==scope)]
   for subset in SUBSETS:
    z=v if subset=='overall' else [r for r in v if r['group_corner']];out.append((scope,arm,subset,z))
 return out

def report(rs):
 validate_rows(rs);out={s:{} for s in SCOPES}
 for s,a,t,z in groups(rs):out[s].setdefault(a,{})[t]=summarize([[numeric(r[f]) for f in H] for r in z])
 for s in SCOPES:
  for a in ARMS:
   q=out[s][a];x=np.array([[np.nan if v is None else v for v in r] for r in q['corner']['pairwise_rho']]);y=np.array([[np.nan if v is None else v for v in r] for r in q['overall']['pairwise_rho']]);q['corner_minus_overall_rho']=aslist(x-y)
 return out

def fmt(x):return 'undefined' if x is None else str(x) if isinstance(x,(int,str)) else f'{x:.6g}'
def terminal(z,control='PASS',runtime=True):
 if control!='PASS':return 'FAIL'
 if not runtime:return 'RUNTIME_STOP'
 if not sum(z['all'][a]['overall']['n'] for a in ARMS):return 'EMPTY'
 if not sum(z['all'][a]['corner']['n'] for a in ARMS):return 'NO_CORNER'
 if not any(z['all'][a]['corner']['spectrum']['status']=='OK' for a in ARMS):return 'UNDEFINED'
 return 'PASS'

def terminal_markdown(z,control='PASS',runtime=True):return 'Status: '+terminal(z,control,runtime)+'\n\n'+markdown(z)
def markdown(z):
 lines=['# Synthetic H dependence','', '|Scope|Arm|Overall N|Corner N|Complete corner N|Active H|Rank|PR|Status|','|---|---|---:|---:|---:|---:|---:|---:|---|']
 for s in SCOPES:
  for a in ARMS:
   q=z[s][a];sp=q['corner']['spectrum'];lines.append('|'+ '|'.join(map(fmt,[s,a,q['overall']['n'],q['corner']['n'],sp['n'],sp['available_features'],sp['rank'],sp['participation_ratio'],sp['status']]))+'|')
 for s in SCOPES:
  for a in ARMS:
   for t in SUBSETS:
    q=z[s][a][t];lines.extend(['',f'## {s} {a} {t}: N={q["n"]}','','Pairwise-complete Spearman coefficients (N matrix in JSON); no spectral interpretation.','', '|Feature|'+'|'.join(H)+'|','|---|'+'|'.join(['---:']*len(H))+'|'])
    for f,row in zip(H,q['pairwise_rho']):lines.append('|'+f+'|'+'|'.join(map(fmt,row))+'|')
    lines.extend(['', 'Complete-defined spectrum: '+canonical(q['spectrum']), ''])
 return '\n'.join(lines).rstrip()+'\n'

def export(rs,where=D):
 z=report(rs)
 where.mkdir(parents=True,exist_ok=True)
 for s in SCOPES:(where/('MATRICES_'+s.upper()+'.json')).write_text(canonical(dict(H_ORDER=list(H),scope=s,arms=z[s]))+'\n')
 (where/'MATRICES.md').write_text(markdown(z));return z
