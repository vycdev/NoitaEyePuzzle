import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,sys,subprocess,time,statistics,math,hashlib
from pathlib import Path
from scipy.stats import t,nct,binomtest
import numpy as np
from scorer import score,NAMES
P=Path(__file__).resolve().parent;G=P/'generated';F=G/'factory';G.mkdir(exist_ok=True);(G/'tmp').mkdir(exist_ok=True);(G/'cache').mkdir(exist_ok=True)
def norm(x):return json.dumps(json.loads(json.dumps(x,allow_nan=False)),sort_keys=True,separators=(',',':'))
def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(p):return [json.loads(x) for x in open(p)]
def generate(jobs,d):
 d.mkdir(parents=True,exist_ok=False);save(d/'jobs.json',jobs);env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(F),EDIT_NAMESPACE='271000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'generate.cjs'),str(d/'jobs.json'),str(d/'raw.jsonl')],env=env,check=True)
 return read(d/'raw.jsonl')
def control(d):
 old=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main'); raw=read(old/'raw.jsonl')[:8]; expected=read(old/'scores.jsonl')[:8]
 comparisons=[]
 for x,y in zip(raw,expected):
  z=score(x); v={k:y[k] for k in ('S2','E8','lag_counts','opportunities','hits','joint','graph')}; actual={k:z[k] for k in v};comparisons.append(norm(v)==norm(actual))
 assert all(comparisons)
 q=generate([{'trial':560000000,'arms':['NAT','IDENTITY','WSH','LSH']}],d);a,b=q[:2];expected={k:v for k,v in a.items() if k not in ('arm','seed')};actual={k:v for k,v in b.items() if k not in ('arm','seed')};assert norm(expected)==norm(actual);assert q[2]['wordOk'] and q[3]['letterOk']
 out={'expected_first':'8/8 exact scorer matches; identity exact; WSH and LSH multisets exact','scorer_matches':comparisons,'identity':norm(expected)==norm(actual),'word_multiset':q[2]['wordOk'],'letter_multiset':q[3]['letterOk']};save(P/'CONTROL.json',out);return out
def trials(n,skip=0):
 vals=[];x=560000000
 while len(vals)<2*(n+skip):
  if x%9<3:vals.append(x)
  x+=1
 en=vals
 vals=[];x=560000000
 while len(vals)<2*(n+skip):
  if x%9>=3:vals.append(x)
  x+=1
 fi=vals
 return [z for i in range(skip//2,(skip+n)//2) for z in (en[i],fi[i])]
def measurements(d,ts):
 raw=generate([{'trial':x,'arms':['NAT','WSH','LSH']} for x in ts],d);rows=[]
 for q in raw:
  z=score(q);z.update(trial=q['trial'],arm=q['arm'],book=q['book']['id']);rows.append(z)
 for i in range(0,len(raw),3):
  assert norm(raw[i]['key'])==norm(raw[i+1]['key'])==norm(raw[i+2]['key']);assert len({r['book']['id'] for r in raw[i:i+3]})==1
 save(d/'scores.json',rows);return rows
def power(mean,sd,n=32):
 if sd==0:return float(mean!=0)
 crit=t.ppf(.975,n-1);nc=abs(mean)*math.sqrt(n)/sd
 return float(nct.sf(crit,n-1,nc)+nct.cdf(-crit,n-1,nc))
def pilot(d):
 rows=measurements(d,trials(8)); a=[r['S2'] for r in rows if r['arm']=='NAT']; b=[r['S2'] for r in rows if r['arm']=='LSH'];diff=np.array(a)-b;mean=float(np.mean(diff));sd=float(np.std(diff,ddof=1));p=float(2*t.sf(abs(mean)*math.sqrt(32)/sd,31)) if sd else (0. if mean else 1.)
 from scipy.optimize import brentq
 mde=brentq(lambda v:power(v,sd)-.8,0,max(1,sd*2)) if sd else 0.
 result={'expected_first':'projected paired t p<.05 at 32','n':8,'mean_NAT_minus_LSH':mean,'group_sd':sd,'projected_t_p':p,'power_at_observed_effect':power(mean,sd),'minimum_detectable_difference_80_percent_power':mde,'gate_pass':p<.05};save(P/'PILOT.json',result);return result
if __name__=='__main__':
 mode=sys.argv[1];d=G/sys.argv[2];start=time.monotonic()
 if mode=='control':print(json.dumps(control(d)))
 elif mode=='pilot':print(json.dumps(pilot(d)))
 elif mode=='main':measurements(d,trials(32,8));print('main generated')
 print('elapsed_seconds',time.monotonic()-start)
