"""Second physical coordinate decoder and independent NumPy statistic audit."""
import os,sys
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
import json, math
from pathlib import Path
import random,collections,statistics
import numpy as np
from scipy.stats import rankdata
OPEN=[24,24,24,5,9,5,20,20,20]

def inverse(u):
 z=[0]*len(u)
 for i,p in enumerate(u):z[p]=i
 return z

def decode(p,i):
 k=p['key'];id=k['id'];A=k['A'];base=k['base'];readers=base['read'];clock=inverse(base['deck']);pos=clock[:];history=[];slots=[None]*16;leases={};prev=None;state=0;states=[0,0] if id=='SD' else [0,0,0];ans=[]
 si=inverse(base['S']);ui=[inverse(u)for u in base['actions']];ti=[inverse(u)for u in k['T']]
 def scatter(P,v):return [v[x]for x in P]
 def exchange(P,u,v):
  for label in range(83):
   if P[label]==u:P[label]=v
   elif P[label]==v:P[label]=u
 def guarded(P):
  if prev is not None and P[prev]in readers:exchange(P,P[prev],next(x for x in range(83)if x not in readers))
 def rng(seed):
  # Independent unsigned32 translation, yields integer randomwords.
  s=seed&0xffffffff
  while True:
   s=(s+0x6d2b79f5)&0xffffffff
   z=((s^(s>>15))*(s|1))&0xffffffff
   z^=(z+((z^(z>>7))*(z|61)&0xffffffff))&0xffffffff
   yield(z^(z>>14))&0xffffffff
 for t,c in enumerate(p['S'][i]):
  if id in ['LD20','CF20','SD','MW']:
   if id=='SD':state=states[t%2]
   if id=='MW':state=(states[0]&states[1])|(states[0]&states[2])|(states[1]&states[2])
   order=base['deck'][:];g=rng(state^k['salt']^(((t+1)*2654435761)&0xffffffff))
   for j in range(82,0,-1):
    v=next(g)*(j+1)//4294967296;order[j],order[v]=order[v],order[j]
   bank=[x for x in order if x!=prev][:A]
  else:
   if id in ['EX16','CR','PQ'] or(id=='DL'and t%4):
    current=clock[:]
    if id=='PQ':leases={a:v for a,v in leases.items() if v[1]>t}
    acts=[a for a in slots if a is not None] if id=='CR' else sorted(leases,key=lambda a:(leases[a][0],a)) if id=='PQ' else history
    for a in acts:current=scatter(current,ti[a])
   else:current=pos
   guarded(current);at=inverse(current);bank=[at[r]for r in readers]
  assert c in bank,(id,i,t,c,bank)
  a=bank.index(c);ans.append(a)
  if id in ['LD20','CF20']:state=((state*2)^k['taps'][a if id=='LD20'else c])%1048576
  if id in ['SD','MW']:
   states=[((v*2)^k['extra'][j][a])%(2**([11,23][j] if id=='SD' else 20)) for j,v in enumerate(states)]
  if id in ['SW4','AS','DL','ER','REF']:pos=scatter(pos,ui[a])
  clock=scatter(clock,si)
  if id=='SW4':
   target=inverse(clock)
   for s in [(4*t+j)%83 for j in range(4)]:exchange(pos,s,pos[target[s]])
  if id=='ER':
   target=inverse(clock)
   for site in range(t%4,83,4):exchange(pos,site,pos[target[site]])
  if id=='AS'and a==A-1:pos=clock[:]
  history=(history+[a])[-16:]
  if id=='CR':slots[t%16]=a
  if id=='PQ':leases[a]=(t,t+16)
  prev=c
 assert ans==p['pt'][i],(id,i,'physical decoding mismatch')
 return len(ans)

def independent(S,H=None):
 arrays=[np.asarray(x,dtype=np.int64)for x in S];counts=np.stack([np.bincount(s[o:],minlength=83)for s,o in zip(arrays,OPEN)])
 totals=counts.sum(axis=1);N=int(totals.sum());pooled=counts.sum(axis=0)
 b=(83*int(pooled@pooled)-N*N)/N
 # Diagonal subtraction of aggregate square, no pairwise float centering.
 raw=int(pooled@pooled)-sum(int(c@c)for c in counts)
 centered=raw-(N*N-sum(int(n)**2 for n in totals))/83
 c6=83*centered/N
 lag=np.zeros(64,dtype=np.int64);op=np.zeros(64,dtype=np.int64);on=[];pairs=[]
 for i in range(9):
  for j in range(i+1,9):
   n=min(len(S[i]),len(S[j]));same=arrays[i][:n]==arrays[j][:n];diff=np.flatnonzero(~same)
   if not len(diff)or diff[0]==0:continue
   d=int(diff[0]);end=min(n,d+65);returned=same[d+1:end]
   lag[:len(returned)]+=returned;op[:len(returned)]+=1
   first=np.flatnonzero(returned[:32]);
   if len(first):on.append(int(first[0])+1)
 s2=int(lag[:32].sum());z=dict(b=b,C6=c6,S2=s2,E8=int(lag[:8].sum())/s2 if s2 else None,P8=sum(x<=8 for x in on)/len(on)if on else None,median_onset=statistics.median(on)if on else None,lag_counts=lag.tolist(),opportunities=op.tolist())
 if H is None:return z
 maskb=[np.arange(len(s))<o for s,o in zip(arrays,OPEN)];maskbc=[m.copy()for m in maskb]
 for h in H:
  maskbc[h['i']][h['start']:h['end']]=True;maskbc[h['j']][h['other_start']:h['other_end']]=True
 def pearson(v,bins):
  if not len(v):return None
  c=np.bincount(v,minlength=bins);n=len(v);return(bins*int(c@c)-n*n)/n
 def kept(masks):return np.concatenate([s[~m]for s,m in zip(arrays,masks)])
 def transitions(masks):
  return np.concatenate([(s[:-1]*83+s[1:])[~(m[:-1]|m[1:])]for s,m in zip(arrays,masks)])
 east=counts[[0,2,4,6,8]].sum(axis=0);west=counts[[1,3,5,7]].sum(axis=0);x=rankdata(east);y=rankdata(west);x-=x.mean();y-=y.mean()
 z.update(flatness=pearson(np.concatenate(arrays),83),bc=pearson(kept(maskbc),83),T_b=pearson(transitions(maskb),83*82),T_bc=pearson(transitions(maskbc),83*82),EW_b=float(x@y/np.sqrt((x@x)*(y@y))),doubles=sum(int(np.sum(s[1:]==s[:-1]))for s in arrays))
 return z

