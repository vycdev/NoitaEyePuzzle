from base670 import *
import numpy as np
import ranks670 as R,consumer670 as Q

def design(rs):
 blocks=collections.OrderedDict()
 for r in rs:blocks.setdefault(r['trial'],[]).append(r)
 trials=list(blocks);bi={t:i for i,t in enumerate(trials)};strata=collections.defaultdict(list)
 for t,rr in blocks.items():
  assert len({(r['language'],bookid(r)) for r in rr})==1
  key=(rr[0]['language'],bookid(rr[0]),','.join(sorted(r['id'] for r in rr)));strata[key].append(bi[t])
 return trials,bi,strata

def weights(rs,seed,draws):
 trials,bi,strata=design(rs);rng=np.random.default_rng(seed);w=np.zeros((draws,len(trials)),np.uint16)
 for key,ix in sorted(strata.items()):w[:,ix]=rng.multinomial(len(ix),np.full(len(ix),1/len(ix)),size=draws)
 return w,dict(seed=seed,draws=draws,blocks=len(trials),strata=[dict(language=k[0],book=k[1],arms=k[2],n=len(v)) for k,v in sorted(strata.items())])

def setup(rs):
 from features670 import corner
 trials,bi,strata=design(rs);out=[]
 # Recompute each arm's corner subset from raw lag counts and own graph floors.
 for r in rs:
  if 'lag_counts' in r:assert r['group_corner']==corner(r,r)
 for s,a,t,z in R.groups(rs):
  X=np.asarray([[R.numeric(r[f]) for f in H] for r in z]).reshape((-1,len(H)));out.append((s,a,t,z,X,R.Plan(X),np.array([bi[r['trial']] for r in z],int)))
 return out

def calculate(rs,w,where,independent=False,reference=None):
 where.mkdir(parents=True,exist_ok=True);plans=setup(rs);B=len(w);ng=len(plans);rho=np.full((B,ng,16,16),np.nan);N=np.zeros((B,ng,16,16),np.uint16);eigs=np.full((B,ng,16),np.nan);pr=np.full((B,ng),np.nan);active=np.zeros((B,ng),np.uint16);nc=np.zeros((B,ng),np.uint16);masses=np.zeros((B,ng,16,2),np.uint16);statuses=np.zeros((B,ng),np.uint8);ranks=np.zeros((B,ng),np.uint8)
 t=time.monotonic()
 for b in range(B):
  for k,(s,a,tg,z,X,plan,ix) in enumerate(plans):
   ww=w[b,ix]
   if independent:
    rr,nn,sp=Q.matrix(X,ww)
   else:rr,nn,_,sp=plan.calc(ww)
   rho[b,k]=rr;N[b,k]=nn;nc[b,k]=sp['n'];active[b,k]=sum(1<<H.index(f) for f in sp['active']);statuses[b,k]={'OK':0,'TOO_SMALL_N':1,'ALL_CONSTANT':2}[sp['status']];ranks[b,k]=sp['rank'] or 0
   if sp['eigenvalues'] is not None:eigs[b,k,:len(sp['eigenvalues'])]=sp['eigenvalues']
   if sp['participation_ratio'] is not None:pr[b,k]=sp['participation_ratio']
   masses[b,k,:,0]=np.isnan(X).T@ww;masses[b,k,:,1]=np.isposinf(X).T@ww
  if (b+1)%100==0:print(json.dumps(dict(bootstrap='independent' if independent else 'production',draw=b+1,total=B,seconds=time.monotonic()-t)),flush=True)
 arrays=dict(rho=rho,N=N,eigenvalues=eigs,pr=pr,active=active,complete_N=nc,masses=masses,status=statuses,rank=ranks)
 if reference is not None:
  for key,v in arrays.items():
   if v.dtype.kind=='f':assert np.allclose(v,reference[key],atol=4e-10,rtol=2e-8,equal_nan=True),key
   else:assert np.array_equal(v,reference[key]),key
 np.savez_compressed(where/'draws.npz',**arrays)
 info=dict(draws=B,groups=[dict(scope=s,arm=a,subset=tg) for s,a,tg,*_ in plans],seconds=time.monotonic()-t,independent=independent)
 save('info.json',info,where);return arrays,info

def interval(v):
 v=np.asarray(v);valid=v[~np.isnan(v)];return dict(defined=int(len(valid)),undefined=int(len(v)-len(valid)),q025=float(np.quantile(valid,.025)) if len(valid) else None,q975=float(np.quantile(valid,.975)) if len(valid) else None)

def summary(arr,info):
 out={s:{} for s in SCOPES}
 for k,g in enumerate(info['groups']):
  rr=arr['rho'][:,k];nn=arr['N'][:,k];nc=arr['complete_N'][:,k];act=arr['active'][:,k];sp=[]
  labels=sorted(set(zip(arr['status'][:,k].tolist(),act.tolist())))
  for status,code in labels:
   mask=(arr['status'][:,k]==status)&(act==code);d=code.bit_count();sp.append(dict(status=['OK','TOO_SMALL_N','ALL_CONSTANT'][status],active=[f for j,f in enumerate(H) if code&(1<<j)],draws=int(mask.sum()),N=interval(nc[mask].astype(float)),rank_counts=dict(sorted(collections.Counter(map(str,arr['rank'][mask,k].tolist())).items())),participation_ratio=interval(arr['pr'][mask,k]),eigenvalues=[interval(arr['eigenvalues'][mask,k,j]) for j in range(d)]))
  q=dict(draws=len(act),pairwise95=[[interval(rr[:,i,j]) for j in range(16)] for i in range(16)],pairwise_N95=[[interval(nn[:,i,j].astype(float)) for j in range(16)] for i in range(16)],complete_N=interval(nc.astype(float)),undefined_PR=int(np.isnan(arr['pr'][:,k]).sum()),spectra_by_active_set=sp,null_mass95={f:interval(arr['masses'][:,k,j,0].astype(float)) for j,f in enumerate(H)},infinite_mass95={f:interval(arr['masses'][:,k,j,1].astype(float)) for j,f in enumerate(H)})
  if g['subset']=='corner':q['corner_minus_overall95']=[[interval(rr[:,i,j]-arr['rho'][:,k-1,i,j]) for j in range(16)] for i in range(16)]
  out[g['scope']].setdefault(g['arm'],{})[g['subset']]=q
 return out

def export_summary(arr,info,where):
 z=summary(arr,info)
 where.mkdir(parents=True,exist_ok=True)
 for s in SCOPES:(where/('BOOTSTRAP_'+s.upper()+'.json')).write_text(canonical(dict(scope=s,draws=info['draws'],arms=z[s]))+'\n')
 return z
