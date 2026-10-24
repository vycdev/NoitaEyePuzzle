"""Independent pair-difference replay of the retained linear minima and controls."""
import json,hashlib,random
from pathlib import Path
import dictionary_linear_depth as calc
ROOT=calc.ROOT;OUT=calc.OUT
raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
rows=[v['values'][1:] for v in json.loads(raw)['messages'].values()];reference=max(range(9),key=lambda i:len(rows[i]));T=len(rows[reference])
def replay(a,b):
 inv=pow(a[0],-1,83);d=[[0]*len(x) for x in rows];peak=1;position=0
 for t in range(T):
  values=[]
  for i,x in enumerate(rows):
   if t>=len(x):continue
   D=x[t]-rows[reference][t]
   prior=sum(a[j]*d[i][t-j] for j in range(1,len(a)) if t>=j)
   fb=sum(b[j-1]*(x[t-j]-rows[reference][t-j]) for j in range(1,len(b)+1) if t>=j)
   d[i][t]=inv*(D-prior-fb)%83;values.append(d[i][t])
  # Brute-force every common shift rather than the sorted circular-gap formula.
  k=min(1+max((v-shift)%83 for v in values) for shift in range(83))
  if k>peak:peak=k;position=t
 return peak,position
checks=[]
for p in sorted(OUT.glob('LINEAR_P*.json')):
 r=json.loads(p.read_bytes());k,t=replay(r['plaintext_weights'],r['ciphertext_weights']);assert k==r['minimum_K'];checks.append(dict(receipt=p.name,K=k,position=t,kind='minimum witness replay'))
for w in range(1,7):
 k,t=replay([1]*w,[]);r=json.loads((OUT/'LINEAR_ALL_ONES.json').read_bytes())[w-1];assert k==r['K'];checks.append(dict(width=w,K=k,kind='all-ones independent replay'))
rng=random.Random(2026102304);lens=calc.np.array(list(map(len,rows)),calc.np.int64);c=calc.np.zeros((9,T),calc.np.int64)
for i,x in enumerate(rows):c[i,:len(x)]=x
for _ in range(40):
 w=rng.randrange(1,5);f=rng.randrange(0,3);a=[rng.randrange(1,83)]+[rng.randrange(83) for _ in range(w-1)];b=[rng.randrange(83) for _ in range(f)];k,t=replay(a,b);observed,_=calc.evaluate(c,lens,calc.np.array(a,calc.np.int64),calc.np.array(b,calc.np.int64));assert k==observed;checks.append(dict(a=a,b=b,K=k,kind='random independent recurrence replay'))
calc.save('LINEAR_INDEPENDENT_REPLAY.json',dict(reference_branch=reference,checks=checks,seed=2026102304,scope='Pair-difference recurrence against the longest branch, with brute-force common shifts, independently checks circular-arc/inverse-filter evaluation. Exhaustive coefficient counts remain in retained family receipts. No keystream or plaintext fit.'))
print('Independent linear replay passed',flush=True)
