from common872 import *
from source872 import generate,books
from codec872 import make_key,encode
from decoder872 import decode
from kernel872 import expected_counts
import numpy as np

def source_transport(pt,key):
 """Path-specific uniform-reader benchmark, with independent direct return test."""
 A=len(key['read']);bank=set(key['read']);h=[0,0,0];eq=[0,0,0]
 for body in pt:
  q=[-1]*key['d'];rd=[];pull=[]
  for a in body:
   rd.append(key['read'][(a+sum(v+1 for v in q if v>=0))%A]);old=q.pop(0);pull.append(key['S']if old<0 else key['actions'][old]);q.append(a)
  for gap in [2,3,4]:
   for t in range(len(body)-gap):
    # A slot at final time is pulled back through each committed permutation.
    transport=list(range(83))
    for U in pull[t:t+gap]:transport=[transport[p]for p in U]
    h[gap-2]+=sum(transport[p]in bank for p in bank)
    eq[gap-2]+=transport[rd[t+gap]]==rd[t]
 return [v/A**2 for v in h],eq

def planted_control():
 # Uniform bank-pair baseline h/A², mix with an admitted matching pair.
 rng=random.Random(seed('known-correlation'));A=27;k=make_key(872000009,A);U=k['actions'][0];T=[U[U[p]]for p in range(83)]
 pairs=[(a,b)for a in k['read']for b in k['read']];yes=[(a,b)for a,b in pairs if T[b]==a];q0=len(yes)/A**2;mix=.2;n=200000
 assert yes
 hits=sum(T[b]==a for a,b in [rng.choice(yes if rng.random()<mix else pairs)for _ in range(n)])
 measured=hits/n-q0;expected=mix*(1-q0);se=math.sqrt((q0+expected)*(1-q0-expected)/n)
 assert abs(measured-expected)<5*se
 return dict(n=n,mixture= mix,baseline=q0,known_correction=expected,measured_correction=measured,se=se,passed=True)

def main():
 clock('stage1_before');start=time.monotonic();keys={};rows=[];path=G/'stage1_packets.jsonl'
 with path.open('x')as f:
  for i in range(256):
   s=generate(872100000+i,i);assert not s['reject'];tag=(s['A'],(i//2)%4)
   if tag not in keys:keys[tag]=make_key(seed('stage1-fixed',*tag),s['A'])
   k=keys[tag];S=[encode(p,k)for p in s['pt']];assert [decode(c,k)for c in S]==s['pt']
   base,g=source_transport(s['pt'],k);direct=[sum(b[t]==b[t+gap]for b in S for t in range(len(b)-gap))for gap in [2,3,4]];assert g==direct
   v=2*g[0]+g[1];h=2*base[0]+base[1];bound=1000*(4*s['A']-83)/s['A']**2;assert h>=bound-1e-9
   r=dict(trial=s['trial'],language=s['language'],A=s['A'],book=s['book'],fixed_key=tag[1],gaps=g,path_benchmark=base,W=v,benchmark_W=h,alignment_correction=v-h,necessary_correction=31-bound)
   rows.append(r);f.write(canon(dict(source=s,key=k,S=S,row=r))+'\n')
   if i%32==31:clock('stage1_progress',n=i+1)
 out=dict(n=len(rows),keys=len(keys),control=planted_control(),groups={})
 for A in [27,30]:
  rr=[r for r in rows if r['A']==A];C=np.array([r['alignment_correction']for r in rr]);bound=1000*(4*A-83)/A**2
  out['groups'][str(A)]=dict(n=len(rr),mean_gaps=np.mean([r['gaps']for r in rr],axis=0).tolist(),mean_W=float(np.mean([r['W']for r in rr])),mean_path_benchmark=float(np.mean([r['benchmark_W']for r in rr])),alignment_correction=float(C.mean()),correction_se=float(C.std(ddof=1)/math.sqrt(len(C))),bound=bound,required_reduction=bound-31,required_rate=(bound-31)/1000,required_relative_reduction=(bound-31)/bound)
 write(D/'STAGE1.json',out);checkpoint('stage1_complete',seconds=time.monotonic()-start,packets=len(rows),all_direct_counts_equal=True)

if __name__=='__main__':main()
