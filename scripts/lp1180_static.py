"""Exact singleton-step specialization of LP: unary domains plus Hall matching.

This avoids branching on letter names when the text clock is in fact fixed.
It is a development sizing diagnostic, never a successful binary-step result.
"""
from lp1180_model import *
def decode(x):
 cfg=x['config'];assert cfg['family']=='LP' and len(cfg['steps'])==1 and all(len(cfg[k])==1 for k in ('periods','ranks','multipliers','powers')) and all(len(v)==1 for v in cfg['body_offsets']);key=dict(period=cfg['periods'][0],rank=cfg['ranks'][0],multiplier=cfg['multipliers'][0],power=cfg['powers'][0],offsets=[v[0] for v in cfg['body_offsets']],steps=cfg['steps']*27);start=time.monotonic();s=cfg['steps'][0]
 def table(b,t):
  j=(t*s if t<49 else 49-ALIGN[b]+key['offsets'][b]+(t-49)*s)%key['period'];return tab(key['period'],key['rank'],key['multiplier'],key['power'],0,b,t>=49,j)
 def at(ct):
  d=[ALL]*83
  if x.get('sigma'):
   for z,g in enumerate(x['sigma']):d[g]=1<<z
  for b,row in enumerate(ct):
   for t,g in enumerate(row):
    T=table(b,t);a=x.get('crib',[])[b][t] if b<len(x.get('crib',[])) and t<len(x['crib'][b]) else -1;d[g]&=sum(1<<v for v in T) if a is None or a<0 else 1<<T[a]
    if not d[g]:return None
  q=matching(d)
  if q is None:return None
  sig=[q.index(z) for z in range(83)];pt=[[table(b,t).index(q[g]) for t,g in enumerate(row)] for b,row in enumerate(ct)];assert replay(cfg,key,sig,pt)==ct;return dict(key=key,sigma=sig,plaintext=pt)
 ct=x['ct'];n=sum(map(len,ct));w=at(ct);o=dict(status='SAT' if w else 'UNSAT',complete=True,seconds=0,nodes=1,solved_horizon=n if w else 0)
 if w:o.update(w,exact_reencryption=True)
 elif x.get('first_death'):
  lo=0;hi=n;last=None;trace=[]
  while hi-lo>1:
   h=(hi+lo)//2;ww=at(prefix(ct,h));trace.append(dict(horizon=h,status='SAT' if ww else 'UNSAT'))
   if ww:lo=h;last=ww
   else:hi=h
  o.update(first_death_cell=hi,first_death_bracket=[hi,hi],solved_horizon=lo,prefix_witness=last,first_death_trace=trace)
 o['seconds']=time.monotonic()-start;return o
