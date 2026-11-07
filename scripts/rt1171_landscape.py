"""Report-only synthetic perturbations around exposed true puzzle keys."""
from rt1171_model import *
import bisect

def sampler(rng,x):
 pairs=[];weights=[];z=1
 for v in range(1,83):
  for w in range(v+1,83):z+=v*w;pairs.append((v,w));weights.append(z)
 while True:
  h=rng.randrange(z)
  if h==0:s=[]
  else:
   v,w=pairs[bisect.bisect_right(weights,h)];s=[[rng.randrange(v),v],[rng.randrange(w),w]]
  if legal_tape(s,x,83,27):return s

def main():
 clock('stage1_landscape_start')
 rng=random.Random(1171010101);rows=[]
 for i in range(2):
  ans=read(G/f'answers/development{i}.json');inp=read(G/f'inputs/development{i}.json');pt=ans['plaintext'];s=ans['key']['tapes'];q=ans['key']['q'];ct=inp['ciphertext'];data=[]
  for k in(1,2,4,8):
   vals=[]
   for j in range(128):
    ts=[v[:]for v in s]
    for x in rng.sample(list(range(1,27)),k):
     while True:
      v=sampler(rng,x)
      if v!=s[x]:break
     ts[x]=v
    out=encrypt(pt,ts,q);vals.append(sum(a==b for row,truth in zip(out,ct)for a,b in zip(row,truth)))
   data.append(dict(changed_letters=k,n=len(vals),mean_correct=sum(vals)/len(vals),minimum=min(vals),maximum=max(vals),samples=vals))
  rows.append(dict(plant=1168100000+i,true_score=1027,perturbations=data))
 write(R/'LANDSCAPE1171.json',dict(status='MEASURED_REPORT_ONLY',random_replacements='uniform legal TC2 action endpoints, distinct chosen nonzero letters',rows=rows,diagnostic_not_gate=True))
 clock('stage1_landscape_complete')
if __name__=='__main__':main()
