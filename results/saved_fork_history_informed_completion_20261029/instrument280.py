#!/usr/bin/env python3
"""Step 280 independent pair instrument and exhaustive synthetic preflight."""
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[x]='1'
import itertools, json, random, hashlib, time
from pathlib import Path
import numpy as np
from scipy.stats import beta
P=Path(__file__).parent
B=((1,4),(5,8),(9,16),(17,32),(33,64)); K=(4,8,16,32)
def reason(a,b):
 n=min(len(a),len(b))
 for i in range(n):
  if a[i]!=b[i]: return i, 'no_positive_prefix' if i==0 else 'fork'
 return None,'identical' if len(a)==len(b) else 'strict_prefix'
def direct(a,b,x,y):
 d,r=reason(a,b); e,_=reason(x,y)
 if r!='fork': return (r,d,e,None,None,None,None)
 n=max(0,min(len(a),len(b),len(x),len(y))-d-1)
 sn=max(0,min(len(x),len(y))-d-1); cn=min(len(a),len(b))-d-1
 missing=d>=min(len(x),len(y));fork=None if missing else int(x[d]!=y[d]); post=tuple(sum(x[d+t]!=y[d+t] for t in range(1,k+1)) if n>=k else None for k in K)
 bins=tuple((sum(x[d+t]==y[d+t] for t in range(lo,min(hi,sn)+1)),sum(x[d+t]!=y[d+t] for t in range(lo,min(hi,sn)+1)),max(0,min(hi,sn)-lo+1),sum(a[d+t]==b[d+t] for t in range(lo,min(hi,cn)+1)),max(0,min(hi,cn)-lo+1)) for lo,hi in B)
 return ('missing_source' if missing else 'fork',d,e,n,fork,post,bins)
def streaming(a,b,x,y):
 mismatch=[i for i,(u,v) in enumerate(zip(a,b)) if u!=v];d=mismatch[0] if mismatch else None
 source_mismatch=[i for i,(u,v) in enumerate(zip(x,y)) if u!=v];e=source_mismatch[0] if source_mismatch else None
 r=('no_positive_prefix' if d==0 else 'fork') if d is not None else ('identical' if len(a)==len(b) else 'strict_prefix')
 if r!='fork':return (r,d,e,None,None,None,None)
 missing=d>=min(len(x),len(y));avail=max(0,min(len(a),len(b),len(x),len(y))-d-1)
 prefixes=[0]; bins=[[0,0,0,0,0] for _ in B]
 sn=max(0,min(len(x),len(y))-d-1);cn=min(len(a),len(b))-d-1
 for t in range(1,min(max(sn,cn),64)+1):
  j=next(j for j,(_,hi) in enumerate(B) if t<=hi)
  if t<=sn:
   m=int(x[d+t]!=y[d+t]);bins[j][0]+=1-m;bins[j][1]+=m;bins[j][2]+=1
   if t<=avail:prefixes.append(prefixes[-1]+m)
  if t<=cn:bins[j][3]+=int(a[d+t]==b[d+t]);bins[j][4]+=1
 return ('missing_source' if missing else 'fork',d,e,avail,None if missing else int(x[d]!=y[d]),tuple(prefixes[k] if k<=avail else None for k in K),tuple(map(tuple,bins)))
def main():
 t=time.time(); strings=[v for n in range(4) for v in itertools.product(range(2),repeat=n)]; checks=0
 for q in itertools.product(strings,repeat=4):
  assert direct(*q)==streaming(*q),q;checks+=1
 # Fixed edge assertions, including distinct no-fork causes and both clipping clocks.
 assert direct([],[],[],[])[0]=='identical'
 assert direct([0],[0,1],[0],[0])[0]=='strict_prefix'
 assert direct([0],[1],[0],[1])[0]=='no_positive_prefix'
 assert direct([0,1,2],[0,2,2],[0],[0])[0]=='missing_source'
 r=direct([0,1]+[0]*35,[0,2]+[0]*35,[0,1]+[0]*35,[0,2]+[1]*35)
 assert r[4]==1 and r[5]==(4,8,16,32) and tuple(z+r[4] for z in r[5])==(5,9,17,33)
 r=direct([0,1]+[0]*35,[0,2]+[0]*35,[0,1]+[0]*3,[0,2]+[1]*3)
 assert r[5]==(None,)*4 and r[6][0][2]==3 and r[6][0][4]==4
 r=direct([0,1]+[0]*3,[0,2]+[0]*3,[0,1]+[0]*35,[0,2]+[1]*35)
 assert r[5]==(None,)*4 and r[6][0][2]==4 and r[6][0][4]==3
 rng=random.Random(280000000)
 for _ in range(20000):
  q=[[rng.randrange(4) for _ in range(rng.randrange(100))] for z in range(4)]
  assert direct(*q)==streaming(*q);checks+=1
 # Varied explicit long sources, independently generated ciphertext with forced positive fork.
 for late in (.05,.75):
  for _ in range(512):
   d=rng.randrange(2,8);n=rng.randrange(33,80);a=[rng.randrange(4) for _ in range(d+n+1)];b=a[:d]+[(a[d]+1)%4]+[rng.randrange(4) for _ in range(n)]
   x=[rng.randrange(4) for _ in range(d+n+1)];y=x[:d]+[(x[d]+1)%4]
   for j in range(1,n+1):y.append((x[d+j]+1)%4 if rng.random() < (.75 if j<=8 else late) else x[d+j])
   q=(a,b,x,y); assert direct(*q)==streaming(*q) and direct(*q)[3]>=32;checks+=1
 g=np.random.default_rng(280000000);power={}
 for n in (128,256):
  plant=control=0; total_reduction=0
  for _ in range(2048):
   p=g.binomial(8,.75,n)+g.binomial(24,.05,n);c=g.binomial(32,.75,n)
   diff=int(c.sum()-p.sum());total_reduction+=diff;plant+=int(diff>=8*n)
   a=g.binomial(32,.75,n);b=g.binomial(32,.75,n);control+=int(a.sum()-b.sum()>=8*n)
  lower=float(beta.ppf(.05,plant,2049-plant)) if plant else 0
  power[str(n)]={'mean_reduction':total_reduction/(2048*n),'hits':plant,'n':2048,'lower_one_sided_95':lower,'null_hits':control,'pass':lower>=.8}
 assert all(v['pass'] for v in power.values())
 pins=json.load(open('results/saved_lag_hump_census_20261029/SELECTION_PINS.json')); authenticated=[]
 for v in pins:
  p=Path(v['path']);h=hashlib.sha256()
  with p.open('rb') as f:
   for block in iter(lambda:f.read(1048576),b''):h.update(block)
  assert p.stat().st_size==v['bytes'] and h.hexdigest()==v['sha256'],str(p)
  authenticated.append({'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
 out={'start_utc':'2026-10-29T19:54:23Z','checkpoint_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed_seconds':time.time()-t,'fixture_seed':280000000,'exhaustive_quadruples':50625,'explicit_boundary_assertions':7,'random_quadruples':20000,'explicit_law_pairs':1024,'total_checks':checks,'power':power,'pins':authenticated,'limits':'Preparation only; no production pipeline or census.'}
 (P/'PREFLIGHT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='pins'},indent=2))
if __name__=='__main__':main()
