"""Exact range obstruction for common-stream linear filters; no stream/key fit."""
import sys,json,hashlib,time,itertools,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/dictionary_key_sweep_20261023'
sys.path.insert(0,str(OUT/'generated/deps'))
import numpy as np
from numba import njit
P=83

def save(n,o):
 (OUT/n).write_text(json.dumps(o,indent=2)+'\n',encoding='utf8')

@njit(cache=True)
def arc(v,n):
 s=v.copy()
 for i in range(1,n):
  x=s[i];j=i-1
  while j>=0 and s[j]>x:
   s[j+1]=s[j];j-=1
  s[j+1]=x
 gap=s[0]+83-s[n-1]
 for i in range(1,n):gap=max(gap,s[i]-s[i-1])
 return 84-gap

@njit(cache=True)
def evaluate(c,lens,a,b,cutoff=84):
 n,T=c.shape; w=len(a);v=np.zeros(n,np.int64);y=np.zeros((n,T),np.int64)
 inv=1
 for i in range(1,83):
  if (i*a[0])%83==1:inv=i;break
 bound=1;at=0
 for t in range(T):
  count=0
  for i in range(n):
   if t>=lens[i]:continue
   z=c[i,t]
   for lag in range(1,w):
    if t>=lag:z-=a[lag]*y[i,t-lag]
   for lag in range(1,len(b)+1):
    if t>=lag:z-=b[lag-1]*c[i,t-lag]
   y[i,t]=(z*inv)%83;v[count]=y[i,t];count+=1
  k=arc(v,count)
  if k>bound:bound=k;at=t
  if bound>=cutoff:return bound,at
 return bound,at

@njit(cache=True)
def block(c,lens,width,feedback,a0,incumbent):
 dims=width-1+feedback;total=83**dims
 a=np.zeros(width,np.int64);b=np.zeros(feedback,np.int64);a[0]=a0
 best=incumbent;bestid=-1
 for code in range(total):
  z=code
  for j in range(1,width):a[j]=z%83;z//=83
  for j in range(feedback):b[j]=z%83;z//=83
  k,_=evaluate(c,lens,a,b,best)
  if k<best:best=k;bestid=code
 return best,bestid,total

def unpack(a0,code,width,feedback):
 a=[a0];b=[]
 for _ in range(width-1):a.append(code%83);code//=83
 for _ in range(feedback):b.append(code%83);code//=83
 return a,b

def controls():
 rng=random.Random(20261023);cases=0
 for n in range(1,10):
  for _ in range(100):
   v=[rng.randrange(83) for j in range(n)]
   direct=min(max((x-s)%83 for x in v)+1 for s in range(83))
   assert arc(np.array(v,dtype=np.int64),n)==direct;cases+=1
 for w in range(1,7):
  a=np.array([rng.randrange(1,83)]+[rng.randrange(83) for _ in range(w-1)],dtype=np.int64)
  b=np.array([rng.randrange(83) for _ in range(2)],dtype=np.int64)
  p=np.array([[rng.randrange(30) for _ in range(40)] for i in range(9)],dtype=np.int64)
  key=[rng.randrange(83) for _ in range(40)];c=np.zeros((9,40),dtype=np.int64)
  for i in range(9):
   for t in range(40):c[i,t]=(key[t]+sum(a[j]*p[i,t-j] for j in range(w) if t>=j)+sum(b[j-1]*c[i,t-j] for j in (1,2) if t>=j))%83
  wanted=max(arc(p[:,t],9) for t in range(40))
  assert evaluate(c,np.array([40]*9),a,b)[0]==wanted
 save('LINEAR_CONTROLS.json',dict(arc_cases=cases,synthetic_convolution_cases=6,seed=20261023,Eye_reads=0,gate_credit=0))

def main():
 controls()
 path=ROOT/'data/derived/messages.json';raw=path.read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 msgs={n:v['values'][1:] for n,v in json.loads(raw)['messages'].items()}
 lens=np.array([len(x) for x in msgs.values()],dtype=np.int64)
 c=np.zeros((9,max(lens)),dtype=np.int64)
 for i,x in enumerate(msgs.values()):c[i,:len(x)]=x
 rows=[]
 for w in range(1,7):
  k,at=evaluate(c,lens,np.ones(w,np.int64),np.zeros(0,np.int64))
  rows.append(dict(family='all_ones',width=w,K=int(k),witness_position=int(at),weights=[1]*w,settings=1))
 save('LINEAR_ALL_ONES.json',rows);print(json.dumps(rows),flush=True)
 for width,feedback in [(1,0),(2,0),(3,0),(4,0),(1,1),(2,1),(1,2),(2,2)]:
  begin=time.monotonic();best=84;params=None;count=0
  partial=[]
  for a0 in range(1,83):
   if time.time()>1792791011:raise RuntimeError('Research cap')
   k,code,total=block(c,lens,width,feedback,a0,best);count+=total
   if code>=0:best=int(k);params=unpack(a0,int(code),width,feedback)
   partial.append(dict(a0=a0,incumbent=best,enumerated=int(total)))
   if a0%10==0:print(json.dumps(dict(width=width,feedback=feedback,a0=a0,K=best,seconds=time.monotonic()-begin)),flush=True)
  a,b=params;k,at=evaluate(c,lens,np.array(a,np.int64),np.array(b,np.int64))
  assert k==best
  r=dict(width=width,ciphertext_lags=feedback,minimum_K=best,plaintext_weights=a,ciphertext_weights=b,settings=count,witness_position=int(at),seconds=time.monotonic()-begin,a0_blocks=partial)
  save('LINEAR_P%d_C%d.json'%(width,feedback),r);print(json.dumps(r),flush=True)
if __name__=='__main__':main()
