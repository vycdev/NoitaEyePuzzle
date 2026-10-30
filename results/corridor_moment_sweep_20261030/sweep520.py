"""Frozen corridor moment experiment. One process, one numerical thread."""
import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[n]='1'
import hashlib, json, time, itertools, re, sys
from pathlib import Path
from fractions import Fraction as F
from datetime import datetime, timezone
import numpy as np
from moment520 import curve, operators, normalized
from exact520 import exact_curve
D=Path(__file__).resolve().parent; ROOT=D.parent.parent; GEN=D/'generated'; GEN.mkdir(exist_ok=True)
START=datetime.fromisoformat('2026-10-30T05:59:19+00:00'); LIMIT=10800
MENU=list(itertools.product(range(16,42),(1,2,3,5,8,13),(0,1)))
def clock(stage):
 t=(datetime.now(timezone.utc)-START).total_seconds(); rec=dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),elapsed=t,remaining=LIMIT-t)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
 if t>=LIMIT:raise TimeoutError(stage)
 return rec
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def key(w,m,b,A):
 U=[]
 for a in range(A):
  s=(m*a+b)%w; z=list(range(83))
  for j in range(w):z[2*j]=2*((j+s)%w);z[2*j+1]=2*((j-s)%w)+1
  U.append([(v+1)%83 for v in z])
 return dict(N=83,A=A,read=list(range(0,2*A,2)),actions=U)
def valid(k):
 U=k['actions'];r=k['read'];n=k['N'];return len(set(r))==len(r) and all(sorted(u)==list(range(n)) for u in U) and all(U[a][r[b]]!=r[a] for a in range(len(r)) for b in range(len(r)))
def laws():
 source=ROOT/'results/marathon29_rising_onset_20261030/SOURCE_LAWS.json';rows=json.loads(source.read_text())['books'];nat=json.loads((ROOT/'results/rising_hazard_theory_20261030/NATURAL_K.json').read_text())['books']
 for b,old in zip(rows,nat):
  p=Path(b['pin']['path']); raw=p.read_bytes(); assert sha(raw)==b['pin']['sha256']==old['sha256'] and len(raw)==old['bytes']
  s=normalized(raw,b['language']);assert len(s)==b['total'] and [s.count(c) for c in b['alphabet']]==b['counts']
  assert b['K_histogram']==old['histogram'] and sum(b['K_histogram'])==b['K_total']==old['eligible_fork_pairs'] and b['K_histogram'][0]==0
 assert [sum(x['language']==l for x in rows) for l in ('en','fi')]==[3,6]
 return rows
def decision(e,l,s):return e<=F(1,20) and 2*l>=3*e and (e>0 or l>0) and s<=95
def stats(v):
 e=float(np.mean(v[:4]));l=float(np.mean(v[4:8]));s=36*float(np.sum(v[:32]));return dict(early=e,late=l,ratio=l/e if e else None,difference=l-e,lag9_32=float(np.mean(v[8:32])),lag33_64=float(np.mean(v[32:64])),S2=s,margins=[.05-e,2*l-3*e,95-s])
def combine(bs):
 ls={l:np.mean([v for lang,v in bs if lang==l],axis=0) for l in ('en','fi')};return ls,(ls['en']+ls['fi'])/2
def cell(c,rows):
 bs=[]
 for b in rows:
  k=key(*c,len(b['alphabet'])); assert valid(k)
  bs.append((b['language'],curve(k,np.array(b['counts'],float)/b['total'],b['K_histogram'])))
 ls,bal=combine(bs);return dict(id=list(c),languages={l:stats(v) for l,v in ls.items()},balanced=stats(bal),books=[dict(book=b['book'],lag=v.tolist()) for b,(_,v) in zip(rows,bs)],legal=True)
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def consume(data, expected_ids):
 assert len(data)==len(expected_ids) and [tuple(r['id']) for r in data]==expected_ids
 for r in data:
  assert r['legal'] and len(r['books'])==9
  bs=[(b['language'],np.array(v['lag'])) for b,v in zip(LAWS,r['books'])];ls,bal=combine(bs)
  assert all(len(v)==64 and np.isfinite(v).all() for _,v in bs)
  assert r['balanced']==stats(bal) and r['languages']=={l:stats(v) for l,v in ls.items()}
 return [r for r in data if decision(*[F(str(r['balanced'][x])) for x in ('early','late','S2')])]
def physical(k,pi,hist,T):
 # Enumerate both physical decks and all legal pairs at each tick, independent of moment matrices.
 U=k['actions'];r=k['read'];A=len(r);out=[F(0)]*T
 for K,kw in hist:
  states=[(tuple(range(k['N'])),tuple(range(k['N'])),kw)]
  for t in range(T+1):
   diff=t<K; pairs=[(a,b,pi[a]*pi[b]/(1-sum(x*x for x in pi))) for a in range(A) for b in range(A) if a!=b] if diff else [(a,a,pi[a]) for a in range(A)]
   if t:
    out[t-1]+=sum((p*w for x,y,w in states for a,b,p in pairs if x[r[a]]==y[r[b]]),F(0))
   if t<T:states=[(tuple(x[i] for i in U[a]),tuple(y[i] for i in U[b]),w*p) for x,y,w in states for a,b,p in pairs]
 return out
def controls():
 from machines504 import key as historical
 assert all(key(30,1,0,A)['actions']==historical('COR30',A)['actions'] for A in (27,30))
 old=json.loads((ROOT/'results/rising_hazard_theory_20261030/KEYS.json').read_text())['keys']
 map38={str(A):key(38,1,0,A)['actions']==next(x for x in old if x['family']=='COR38' and x['A']==A)['actions'] for A in (27,30)}
 fixtures=[]
 for A,pi in [(2,[F(1,3),F(2,3)]),(3,[F(1,6),F(1,3),F(1,2)])]:
  n=7; U=[[(i+1)%n for i in range(n)],[(i+2)%n for i in range(n)],[(i+3)%n for i in range(n)]][:A];U[1][0],U[1][3]=U[1][3],U[1][0];k=dict(N=n,A=A,read=list(range(A)),actions=U)
  hist=[0]*9;hist[1]=1;hist[3]=2;hist[8]=1
  exact=physical(k,pi,[(1,F(1,4)),(3,F(1,2)),(8,F(1,4))],4);v=curve(k,np.array(list(map(float,pi))),hist,T=4)
  err=max(abs(float(x)-y) for x,y in zip(exact,v));assert err<1e-12
  C,B,_=operators(k,np.array(list(map(float,pi)))); H=np.eye(n);M=np.zeros((n,n))
  for p,u in zip(pi,U):M[np.arange(n),u]+=float(p)
  wrong=(M@H@M.T-C(H))/(1-sum(float(p*p) for p in pi));mutant=float(np.max(np.abs(B(H)-wrong)));assert mutant>.01
  fixtures.append(dict(A=A,exact=list(map(str,exact)),error=err,wrong_diagonal_error=mutant))
 U0=list(range(1,8))+[0];U1=[2,3,4,1,5,6,7,0];delta=np.argsort(U0)[U1];path=[]
 for i in range(8):path.append(int(delta[0]==0));delta=np.argsort(U0)[delta[U0]]
 assert path==[0,0,0,0,1,1,1,1] and all(u[[0,4][b]]!=[0,4][a] for a,u in enumerate([U0,U1]) for b in range(2))
 tests=[((F(1,25),F(1,25),50),False),((F(1,25),F(7,100),96),False),((F(1,25),F(7,100),90),True),((F(0),F(1,100),90),True),((F(0),F(0),0),False)]
 assert all(decision(*x)==y for x,y in tests)
 return dict(map38_matches_490=map38,physical_fixtures=fixtures,conveyor=path,gate_branches=len(tests))
def certificate(c,rows):
 bs=[]
 for b in rows:
  v=exact_curve(key(*c,len(b['alphabet'])),b['counts'],b['K_histogram'],T=32);bs.append((b['language'],v))
 mix=[sum((sum((v[i] for l,v in bs if l==lang),F(0))/sum(l==lang for l,v in bs) for lang in ('en','fi')),F(0))/2 for i in range(32)]
 e=sum(mix[:4])/4;l=sum(mix[4:8])/4;s=36*sum(mix)
 return dict(id=list(c),early=str(e),late=str(l),S2=str(s),decision=decision(e,l,s))
def main():
 global LAWS
 clock('precheck');LAWS=laws(); checks=controls();save(D/'CONTROLS.json',checks)
 # Freeze exact identities, full code and sources before pilot.
 freeze=dict(menu=[list(c) for c in MENU],composition='U_a(i)=S(T_a(i)), S(i)=(i+1) mod 83; even first w +shift, odd -shift; site82 fixed by T',source='504 book-specific independent K/order-0, equal book in language, equal language',gate='early<=1/20; 2*late>=3*early with at least one positive; S2<=95',code_sha256={p.name:sha(p.read_bytes()) for p in (D/'sweep520.py',D/'moment520.py',D/'exact520.py',D/'machines504.py',D/'common504.py')})
 save(D/'FREEZE.json',freeze);clock('pilot_start')
 start=time.monotonic();pilot=[cell(c,LAWS) for c in [(30,1,0),(38,1,0)]]; elapsed=time.monotonic()-start
 cor=pilot[0]['balanced']; assert abs(cor['ratio']-1.452238225)<1e-9 and abs(cor['S2']-142.508474)<1e-6
 old=json.loads((ROOT/'results/marathon29_rising_onset_20261030/PREDICTIONS.json').read_text());ref=next(x for x in old['rows'] if x['id']=='COR30');assert abs(cor['early']-ref['early'])<1e-11 and abs(cor['late']-ref['late'])<1e-11
 # End-to-end consumer must reject identities, missing, duplicates and changed values even when rehashed.
 consume(pilot,[(30,1,0),(38,1,0)])
 for fault in ('identity','missing','duplicate','rehash'):
  x=json.loads(json.dumps(pilot))
  if fault=='identity':x[0]['id']=[31,1,0]
  if fault=='missing':x.pop()
  if fault=='duplicate':x[1]=x[0]
  if fault=='rehash':x[0]['balanced']['S2']+=1;sha(canonical(x))
  try:consume(x,[(30,1,0),(38,1,0)]);raise RuntimeError('fault accepted '+fault)
  except AssertionError:pass
 forecast=elapsed/2*312*2; remaining=LIMIT-(datetime.now(timezone.utc)-START).total_seconds();pilot_summary=dict(rows=[{k:v for k,v in r.items() if k!='books'} for r in pilot],seconds=elapsed,seconds_per_cell=elapsed/2,two_pass_forecast_seconds=forecast,remaining_seconds=remaining,delivery_reserve=1200,certificate_allowance_seconds=600,controls=checks)
 save(D/'PILOT.json',pilot_summary);clock('pilot_checkpoint')
 if forecast+1800>remaining:
  save(D/'STATUS.json',dict(status='TIME_LIMIT',reason='Measured two-pass forecast plus 600 seconds for certification and 1200 seconds delivery exceeds remaining awake cap.',menu_cells=312,scored_pilot_cells=2,full_sweep='NOT_RUN',forecast=forecast,remaining=remaining));return
 clock('sweep_start');allrows=[cell(c,LAWS) for c in MENU];save(GEN/'table.json',allrows);digest=sha((GEN/'table.json').read_bytes());save(D/'SEAL.json',dict(table_sha256=digest,rows=len(allrows)));clock('sweep_sealed')
 consume(allrows,MENU)
 # Conservative near-boundary cells and all apparent passes require exact arithmetic.
 targets=[r for r in allrows if decision(*[F(str(r['balanced'][x])) for x in ('early','late','S2')]) or min(abs(x) for x in r['balanced']['margins'])<=1e-8 or r['id']==[30,1,0]]
 certs=[certificate(tuple(r['id']),LAWS) for r in targets];save(GEN/'certificates.json',certs)
 # Rebuild by independently repeating entire production in empty owned storage.
 clock('rebuild_start');rebuild=[cell(c,LAWS) for c in MENU];consume(rebuild,MENU);assert canonical(rebuild)==canonical(allrows);assert [certificate(tuple(r['id']),LAWS) for r in targets]==certs
 save(GEN/'rebuild.json',rebuild);clock('rebuild_checkpoint')
 save(D/'STATUS.json',dict(status='COMPLETE',rows=len(allrows),table_sha256=digest,certificates=len(certs)))
if __name__=='__main__':
 raise SystemExit('Disabled: pilot sequencing failed; do not run this main. See STATUS.json.')
