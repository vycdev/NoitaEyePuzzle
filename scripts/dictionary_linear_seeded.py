"""Same mixed linear families with the observed marker as c[-1]."""
import time,json,random
import dictionary_linear_depth as d
from datetime import datetime,timezone
from numba import njit
np=d.np
@njit(cache=True)
def evaluate(c,lens,markers,a,b,cutoff=84):
 n,T=c.shape;y=np.zeros((n,T),np.int64);v=np.zeros(n,np.int64);inv=1
 for z in range(1,83):
  if z*a[0]%83==1:inv=z;break
 best=1;at=0
 for t in range(T):
  count=0
  for i in range(n):
   if t>=lens[i]:continue
   z=c[i,t]
   for lag in range(1,len(a)):
    if t>=lag:z-=a[lag]*y[i,t-lag]
   for lag in range(1,len(b)+1):
    if t>=lag:z-=b[lag-1]*c[i,t-lag]
    elif t-lag==-1:z-=b[lag-1]*markers[i]
   y[i,t]=(inv*z)%83;v[count]=y[i,t];count+=1
  k=d.arc(v,count)
  if k>best:best=k;at=t
  if best>=cutoff:return best,at
 return best,at
@njit(cache=True)
def block(c,lens,markers,w,f,a0,incumbent):
 a=np.zeros(w,np.int64);b=np.zeros(f,np.int64);a[0]=a0;best=incumbent;bid=-1;total=83**(w-1+f)
 for code in range(total):
  z=code
  for j in range(1,w):a[j]=z%83;z//=83
  for j in range(f):b[j]=z%83;z//=83
  k,_=evaluate(c,lens,markers,a,b,best)
  if k<best:best=k;bid=code
 return best,bid,total

def main():
 rng=random.Random(2026102308);cases=0
 for w,f in [(1,1),(2,1),(3,1),(1,2),(2,2),(1,3)]:
  a=np.array([rng.randrange(1,83)]+[rng.randrange(83) for _ in range(w-1)],np.int64);b=np.array([rng.randrange(83) for _ in range(f)],np.int64);markers=np.array([rng.randrange(83) for i in range(9)],np.int64);p=np.array([[rng.randrange(30) for _ in range(40)] for i in range(9)],np.int64);stream=[rng.randrange(83) for _ in range(40)];c=np.zeros((9,40),np.int64)
  for i in range(9):
   for t in range(40):
    value=stream[t]+sum(a[j]*p[i,t-j] for j in range(w) if t>=j)
    for lag in range(1,f+1):value+=b[lag-1]*(c[i,t-lag] if t>=lag else markers[i] if t-lag==-1 else 0)
    c[i,t]=value%83
  want=max(d.arc(p[:,t],9) for t in range(40));observed,_=evaluate(c,np.array([40]*9,np.int64),markers,a,b);assert want==observed;cases+=1
 d.save('LINEAR_SEEDED_CONTROLS.json',dict(synthetic_cases=cases,seed=2026102308,Eye_reads=0,convention='p[t<0]=0; c[-1]=observed c0 marker; c[t<-1]=0; body c1..end includes15header symbols'))
 d.save('LINEAR_SEEDED_PROTOCOL.json',dict(declared_utc=datetime.now(timezone.utc).isoformat(),families=[[1,1],[2,1],[3,1],[1,2],[2,2],[1,3]],a0='1..82',others='0..82',purpose='Same cheap four-coefficient mixed-feedback families; distinguish common-zero and marker-seeded ciphertext prehistory. No outcome-selected convention or keystream/letter fit.'))
 raw=(d.ROOT/'data/derived/messages.json').read_bytes();assert d.hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';messages=[v['values'] for v in json.loads(raw)['messages'].values()];markers=np.array([x[0] for x in messages],np.int64);rows=[x[1:] for x in messages];lens=np.array(list(map(len,rows)),np.int64);c=np.zeros((9,max(lens)),np.int64)
 for i,x in enumerate(rows):c[i,:len(x)]=x
 for w,f in [(1,1),(2,1),(3,1),(1,2),(2,2),(1,3)]:
  best=84;params=None;blocks=[];begin=time.monotonic();count=0
  for a0 in range(1,83):
   assert datetime.now(timezone.utc)<datetime(2026,10,23,21,30,11,tzinfo=timezone.utc)
   k,code,total=block(c,lens,markers,w,f,a0,best);count+=int(total)
   if code>=0:best=int(k);params=d.unpack(a0,int(code),w,f)
   blocks.append(dict(a0=a0,incumbent=best,enumerated=int(total)))
   if a0%10==0:print(w,f,a0,best,time.monotonic()-begin,flush=True)
  a,b=params;k,at=evaluate(c,lens,markers,np.array(a,np.int64),np.array(b,np.int64));assert k==best
  # Independent pair-difference recurrence and brute-force all common shifts.
  ref=max(range(9),key=lambda i:len(rows[i]));diff=[[0]*len(x) for x in rows];check=1;ainv=pow(a[0],-1,83)
  for t in range(max(lens)):
   values=[]
   for i,x in enumerate(rows):
    if t>=len(x):continue
    z=x[t]-rows[ref][t]-sum(a[j]*diff[i][t-j] for j in range(1,w) if t>=j)
    for lag in range(1,f+1):z-=b[lag-1]*((x[t-lag]-rows[ref][t-lag]) if t>=lag else (markers[i]-markers[ref]) if t-lag==-1 else 0)
    diff[i][t]=int(ainv*z)%83;values.append(diff[i][t])
   check=max(check,min(1+max((v-shift)%83 for v in values) for shift in range(83)))
  assert check==best
  d.save('LINEAR_SEEDED_P%d_C%d.json'%(w,f),dict(width=w,ciphertext_lags=f,minimum_K=best,plaintext_weights=a,ciphertext_weights=b,settings=count,witness_position=int(at),seconds=time.monotonic()-begin,feedback_prehistory='observed c0 at-1,zero earlier',independent_pair_replay=True,a0_blocks=blocks));print('finished',w,f,best,flush=True)
if __name__=='__main__':main()
