"""Step462 one-worker frozen dose ladder. Synthetic sources only."""
import inherited474 as B
from inherited474 import Path, json, math, statistics, random, copy, subprocess, time
import numpy as np
from scipy.stats import beta, binomtest
OUT=B.OUT; GEN=B.GEN; ROOT=B.ROOT
DOSED=['M0','M1','M3','LATE','AIM','PLANT']; ARMS=B.ARMS
CTX={'phase':'main','matched':DOSED+['REFRAIN'],'controls':True}
base_score=B.score

def first_returns(S):
 e=[0]*64;r=[0]*64
 for i,a in enumerate(S):
  for b in S[i+1:]:
   d=B.C.lcp(a,b)
   if not 0<d<min(len(a),len(b)):continue
   for L in range(1,min(65,min(len(a),len(b))-d)):
    r[L-1]+=1
    if a[d+L]==b[d+L]:e[L-1]+=1;break
 return dict(events=e,risk=r)

def score(q):
 z=base_score(q)
 if q.get('artificial'):z['first_returns']=q['measurements'].get('first_returns',dict(events=[0]*64,risk=[36]*64))
 else:
  z['first_returns']=first_returns(q['S'])
  if not q['control']:assert z['first_returns']==q['first_returns']
 z['dose']=q.get('dose',0 if q['id'].startswith('NAT') else 1)
 return z
B.score=score

def interval(v):
 v=sorted(v);n=len(v)
 return [v[max(0,math.ceil(.025*n)-1)],v[math.ceil(.975*n)-1]] if n else [None,None]

def bootstrap(ss,name,size=None,reps=4000):
 rng=np.random.default_rng(474005000);pools=[[s[name] for s in ss if s['language']==l] for l in ('en','fi')]
 if any(not p or any(x is None for x in p) for p in pools):return [None,None]
 draws=np.concatenate([rng.choice(p,(reps,len(p) if size is None else size//2),replace=True) for p in pools],axis=1)
 return interval(np.median(draws,axis=1).tolist())

def corner(s):return s['E8'] is not None and s['E8']<=.227 and 55<=s['S2']<=80 and s['joint'] is True

def cell(ss):
 n=len(ss);j=sum(s['joint'] is True for s in ss)
 ci=[0. if j==0 else float(beta.ppf(.025,j,n-j+1)),1. if j==n else float(beta.ppf(.975,j+1,n-j))]
 z=dict(n=n,joint=j,joint95_CP=ci,corner=sum(corner(s) for s in ss),floors={k:sum(s['hits'][k] is True for s in ss) for k in B.FLOORS},unknowns={k:sum(s['hits'][k] is None for s in ss) for k in B.FLOORS},doubles=sum(s['doubles'] for s in ss),conflicts=sum(s['triangle_failures'] for s in ss))
 for k in ['E8','S2','triangle_agreements']:
  xs=[s[k] for s in ss];z[k]=dict(median=statistics.median(xs) if all(x is not None for x in xs) else None,bootstrap95=bootstrap(ss,k),central95=interval([x for x in xs if x is not None]))
 z['lag_counts']=[sum(s['lag_counts'][L] for s in ss) for L in range(64)]
 z['opportunities']=[sum(s['opportunities'][L] for s in ss) for L in range(64)]
 e=[sum(s['first_returns']['events'][L] for s in ss) for L in range(64)];r=[sum(s['first_returns']['risk'][L] for s in ss) for L in range(64)]
 h=[sum(e[u:v])/sum(r[u:v]) if sum(r[u:v]) else None for u,v in [(0,4),(4,8)]]
 z['first_return']=dict(events=e,risk=r,hazard_1_4=h[0],hazard_5_8=h[1],H=h[1]/h[0] if h[0] and h[1] is not None else None,definition='first post-divergence return only; pooled events / at-risk pair clocks; H=h5_8/h1_4')
 return z

def holm(tests):
 ordered=sorted(tests,key=lambda k:(tests[k],k));last=0.;out={}
 for rank,k in enumerate(ordered):last=max(last,min(1.,tests[k]*(len(ordered)-rank)));out[k]=dict(raw_p=tests[k],holm_p=last)
 return out

def finalizer(ss,arms,failed=False):
 cells={a:cell([s for s in ss if s['id']==a]) for x in arms for a in (x,x+'_NULL')}
 matched=[a for a in CTX['matched'] if a in arms];tests={}
 for a in matched:
  xs=[s['E8'] for s in ss if s['id']==a];xs=[x for x in xs if x is not None];n=sum(x!=.227 for x in xs)
  for direction in ['above','below']:
   k=sum((x>.227 if direction=='above' else x<.227) for x in xs)
   tests[a+':'+direction]=float(binomtest(k,n,.5,alternative='greater').pvalue) if n else 1.
 best=min(matched,key=lambda a:(-cells[a]['corner'],cells[a]['E8']['median'] if cells[a]['E8']['median'] is not None else float('inf'),abs(cells[a]['S2']['median']-67),matched.index(a))) if matched else None
 if failed or not CTX.get('controls',True) or any(c['doubles'] or c['conflicts'] for c in cells.values()):v='FAILED_CONTROL'
 elif CTX.get('stop'):v=CTX['stop']
 elif CTX['phase']!='main':v='DEVELOPMENT' if CTX['phase']=='calibration' else 'PILOT_PASS'
 elif best and cells[best]['corner']>=1 and cells[best+'_NULL']['corner']>=cells[best]['corner']:v='NULL_REACHES'
 elif matched and all(cells[a]['E8']['bootstrap95'][0] is not None and cells[a]['E8']['bootstrap95'][0]>.227 for a in matched):v='NO_TWO_LEVER_ESCAPE'
 elif any(cells[a]['E8']['median'] is not None and cells[a]['E8']['median']<=.227 and 55<=cells[a]['S2']['median']<=80 and cells[a]['joint']>=10 for a in matched):v='TWO_LEVER_ESCAPE'
 else:v='TWO_LEVER_PARTIAL'
 escaping=[a for a in matched if cells[a]['E8']['median'] is not None and cells[a]['E8']['median']<=.227 and 55<=cells[a]['S2']['median']<=80 and cells[a]['joint']>=10]
 qualifiers=['HAZARD_SHAPE_MISMATCH'] if v=='TWO_LEVER_ESCAPE' and any(cells[a]['first_return']['H'] is not None and cells[a]['first_return']['H']<=1 for a in escaping) else []
 return dict(verdict=v,cells=cells,matched=matched,best=best,escaping=escaping,qualifiers=qualifiers,holm_E8_tests=holm(tests),context=copy.deepcopy(CTX))
B.finalizer=finalizer

def render(z):
 ls=['# Key/source two-lever corner — numerical report','',f"Verdict: **{z['verdict']}**. Synthetic supplied-key sources only; no unknown readable text sought.",'','|Arm|E8 median [bootstrap95]|S2 median [bootstrap95]|Joint [exact binomial95]|Corner|','|---|---|---|---|---|']
 for a,c in z['cells'].items():ls.append(f"|{a}|{c['E8']['median']} {c['E8']['bootstrap95']}|{c['S2']['median']} {c['S2']['bootstrap95']}|{c['joint']}/{c['n']} {c['joint95_CP']}|{c['corner']}|")
 return '\n'.join(ls)+'\n'
B.render=render
