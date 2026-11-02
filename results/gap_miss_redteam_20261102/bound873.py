print('STEP873 BOUND ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from independent873 import recount_gaps,decode
import numpy as np
lib=C.CDLL(str(G/'bound873.dylib'))
lib.iid873.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_uint64,C.c_void_p]
lib.exhaustive873.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int];lib.exhaustive873.restype=C.c_longlong
lib.transport873.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
def arrays(k):
 return np.array(k['B'],np.int32),np.array([[(p+1)%k['n'] for p in row] for row in k['P']],np.int32)
def exact(k,lengths):
 n=k['n'];A=k['A'];d=k['depth'];B=k['B'];M=np.zeros((n,n));b=np.zeros(n);b[B]=1
 for p in k['P']:
  for x,y in enumerate(p):M[x,(y+1)%n]+=1/A
 v={0:b}
 for g in range(1,4):v[g]=M@v[g-1]
 result=[]
 for g in [2,3]:
  total=0.
  for length in lengths:
   for t in range(min(d,length-g)):
    blank=min(g,d-t);vec=np.roll(b,-blank)
    for z in range(g-blank):vec=M@vec
    total+=float(b@vec)/A**2
   total+=max(0,length-g-d)*float(b@v[g])/A**2
  result.append(total)
 return 2*result[0]+result[1],result
def exhaustive():
 clock('bound_exhaustive_before');out=[];violation=[]
 for n,A in [(4,2),(5,2)]:
  count=0;worst=1e9;length=9
  for B in itertools.combinations(range(n),A):
   if any((x+1)%n in B for x in B):continue
   comp=[x for x in range(n) if x not in B];ps=[]
   for a in itertools.permutations(B):
    for b in itertools.permutations(comp):
     p=list(range(n))
     for x,y in zip(B,a):p[x]=y
     for x,y in zip(comp,b):p[x]=y
     ps.append(p)
   for p in itertools.product(ps,repeat=A):
    for d in [3,4]:
     k=dict(n=n,A=A,depth=d,B=list(B),P=list(p),D=list(range(n)),start=0);bank,pulls=arrays(k)
     W=int(lib.exhaustive873(n,A,d,bank.ctypes.data,pulls.ctypes.data,length));bound=(length-3)*max(0,4*A-n)*A**(length-2)
     if W<bound:violation.append([n,A,B,d,W,bound])
     expected,_=exact(k,[length]);assert abs(W/A**length-expected)<1e-10,(k,W/A**length,expected)
     worst=min(worst,W/A**length-(length-3)*max(0,4*A-n)/A**2);count+=1
  out.append(dict(n=n,A=A,depths=[3,4],length=length,complete_key_depth_cases=count,minimum_margin=worst))
 # A non-independent contiguous bank gives a true zero-W violation at startup
 # and thereafter, and is rejected by the same lawful-bank checker.
 k=dict(n=5,A=2,depth=3,B=[0,1],P=[list(range(5))]*2,D=list(range(5)),start=0);bank,pulls=arrays(k)
 W=int(lib.exhaustive873(5,2,3,bank.ctypes.data,pulls.ctypes.data,9))/2**9;r=np.zeros(3)
 lib.iid873(5,2,3,bank.ctypes.data,pulls.ctypes.data,np.array([9],np.int32).ctypes.data,1,4096,seed('mutant'),r.ctypes.data)
 assert not lawful(k) and W<4.5 and r[0]<4.5
 write(D/'BOUND_EXHAUSTIVE.json',dict(cases=out,violations=violation,mutant=dict(bank=k['B'],n=5,A=2,exact_W=W,bound=4.5,direct_mean=r[0],lawful_rejected=not lawful(k))))
 assert not violation
 clock('bound_exhaustive_complete',cases=sum(x['complete_key_depth_cases'] for x in out))
def adversarial():
 clock('bound_adversarial_before');out=[]
 for n,A in [(11,4),(17,6),(23,8),(41,14)]:
  best=None
  for i in range(3000):
   k=key(seed('adversarial',n,i),A,n,3+i%2)
   # Full-side arbitrary permutations are more adversarial than six swaps.
   rng=random.Random(seed('perm',n,i))
   for p in k['P']:
    for side in (k['B'],[x for x in range(n) if x not in k['B']]):
     vals=rng.sample(side,len(side))
     for x,y in zip(side,vals):p[x]=y
   w,_=exact(k,[25]);bound=22*max(0,4*A-n)/A**2
   if best is None or w<best['W']:best=dict(W=w,bound=bound,margin=w-bound,bank=k['B'],depth=k['depth'],trial=i)
   assert w>=bound-1e-10
  out.append(dict(n=n,A=A,keys=3000,best=best))
 write(D/'BOUND_ADVERSARIAL.json',out);clock('bound_adversarial_complete')
def full():
 clock('bound_64keys_before');folder=G/'bound';folder.mkdir(exist_ok=True);rows=[];lens=np.array(L,np.int32)
 with (folder/'packets.jsonl').open('w') as f:
  for i in range(64):
   A=27 if i%2==0 else 30;k=key(873200000+i,A);bank,pulls=arrays(k);iid=np.zeros(3)
   lib.iid873(83,A,3,bank.ctypes.data,pulls.ctypes.data,lens.ctypes.data,9,256,seed('iid',i),iid.ctypes.data)
   expected,gg=exact(k,L);bound=1000*(4*A-83)/A**2;assert expected>=bound-1e-9
   for packet in range(4):
    s=source(873210000+i*4+packet,i+64*packet);ct,hist=encode(s['pt'],k,True);assert decode(ct,k)==s['pt'];gaps=recount_gaps(ct);obs=2*gaps[0]+gaps[1]
    # Python observer directly composes the recorded pull paths.
    mass=[]
    Bset=set(k['B'])
    for g in [2,3]:
     h=0
     for text,actions in zip(s['pt'],hist):
      for t in range(len(text)-g):
       for z in k['B']:
        p=z
        for step in range(t+g-1,t-1,-1):p=actions[step][p]
        h+=p in Bset
     mass.append(h/A**2)
    H=2*mass[0]+mass[1];assert H>=bound-1e-9
    native=np.zeros(6);flat=np.array(sum(s['pt'],[]),np.int32)
    lib.transport873(83,A,3,bank.ctypes.data,pulls.ctypes.data,flat.ctypes.data,lens.ctypes.data,9,native.ctypes.data)
    assert native[5]==0 and native[0]==gaps[0] and native[1]==gaps[1] and np.max(np.abs(native[2:4]-mass))<1e-9
    row=dict(key=i,packet=packet,A=A,book=s['book'],W=obs,H=H,correction=obs-H,iid_mean=float(iid[0]),iid_SE=float(iid[1]),exact_iid_W=expected,bound=bound)
    rows.append(row);f.write(canon(dict(key=k,source=s,ct=ct,row=row))+'\n')
   if i%8==0:clock('bound_64keys_progress',completed=i+1)
 write(folder/'rows.json',rows)
 summary={}
 for A in [27,30]:
  rr=[r for r in rows if r['A']==A];means=[np.mean([r['correction'] for r in rr if r['key']==i]) for i in sorted(set(r['key'] for r in rr))]
  ks=[next(r for r in rr if r['key']==i) for i in sorted(set(r['key'] for r in rr))]
  summary[str(A)]=dict(keys=len(means),packets=len(rr),correction_mean=float(np.mean(means)),cluster_key_SE=float(np.std(means,ddof=1)/np.sqrt(len(means))),W_mean=float(np.mean([r['W'] for r in rr])),H_mean=float(np.mean([r['H'] for r in rr])),iid_exact_mean=float(np.mean([r['exact_iid_W'] for r in ks])),iid_simulation_mean=float(np.mean([r['iid_mean'] for r in ks])),iid_min_exact_margin=min(r['exact_iid_W']-r['bound'] for r in ks),iid_max_abs_simulation_error=max(abs(r['exact_iid_W']-r['iid_mean']) for r in ks),bound=ks[0]['bound'])
 write(D/'BOUND_64KEYS.json',dict(summary=summary,packets_per_key=4,iid_packets_per_key=256,all_direct_transport_agree=True,rows=rows));clock('bound_64keys_complete')
if __name__=='__main__':
 if sys.argv[1]=='all':exhaustive();adversarial();full()
 elif sys.argv[1]=='tiny':exhaustive();adversarial()
 elif sys.argv[1]=='full':full()
