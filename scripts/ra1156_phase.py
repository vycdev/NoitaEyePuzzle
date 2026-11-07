"""Frozen ciphertext-only equal-phase coincidence statistic for puzzle rotors."""
from ra1156_common import *
THRESHOLD=6.0

def phase(ct,n=83):
 pairs=[]
 for i,j in itertools.combinations(range(len(ct)),2):
  hits=[0]*n;counts=[0]*n
  for t,c in enumerate(ct[i]):
   for u,z in enumerate(ct[j]):
    delta=(t-u)%n;counts[delta]+=1;hits[delta]+=c==z
  rates=[h/k for h,k in zip(hits,counts)];best=max(range(n),key=lambda d:(rates[d],-d));hr=sum(hits)-hits[best];nr=sum(counts)-counts[best]
  z=(rates[best]-hr/nr)/math.sqrt((1/n)*(1-1/n)*(1/counts[best]+1/nr))
  pairs.append(dict(i=i,j=j,best_delta=best,hits=hits[best],comparisons=counts[best],rest_hits=hr,rest_comparisons=nr,z=z,above=z>=THRESHOLD,unique=sum(r==rates[best] for r in rates)==1))
 ds={0:0};edges=[p for p in pairs if p['above'] and p['unique']]
 while True:
  old=len(ds)
  for p in edges:
   i,j,d=p['i'],p['j'],p['best_delta']
   if i in ds and j not in ds:ds[j]=(ds[i]+d)%n
   elif j in ds and i not in ds:ds[i]=(ds[j]-d)%n
  if len(ds)==old:break
 consistent=all(i not in ds or j not in ds or (ds[j]-ds[i])%n==p['best_delta'] for p in edges for i,j in [(p['i'],p['j'])])
 return dict(pairs=pairs,max_z=max(p['z'] for p in pairs),threshold=THRESHOLD,above_threshold=len(edges),connected=len(ds)==len(ct),consistent=consistent,dials=[ds.get(b) for b in range(len(ct))],dial_inference_accepted=len(ds)==len(ct) and consistent)

def copies(ct,source,ds,n=83):
 rows=[]
 for b,s,c,t,k in source['pairs']:
  a=ct[b][s:s+k];z=ct[c][t:t+k]
  repeats=[(i,j) for i in range(k) for j in range(i+1,k) if a[i]==a[j]];reverse=[(i,j) for i in range(k) for j in range(i+1,k) if z[i]==z[j]]
  transport=sum(z[i]==z[j] for i,j in repeats)
  rows.append(dict(body1=b,start1=s,body2=c,start2=t,length=k,phase_difference=(ds[c]+t-ds[b]-s)%n,repeated_pairs_first=len(repeats),repeated_pairs_second=len(reverse),transported_pairs=transport,isomorph=pattern(a)==pattern(z),nontrivial_repeats=bool(repeats or reverse)))
 return rows
