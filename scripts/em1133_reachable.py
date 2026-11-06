"""Design-agnostic exact forward-cell reachability adapter for future screens.

Callers supply initial state, cell transition, quotient and chart. A quotient
must be closed (equal quotients have identical projected successors/emissions).
A cap returns CAPPED and grants no exclusion; no sampled negative is accepted.
"""
def reachable_relations(initial,step,chart,lengths,n,projection=lambda s:s,switch=49,state_cap=100000):
 import numpy as np
 maps={};states={projection(initial)}
 for t in range(max(lengths)-1):
  # step(state,a,t) yields (site,next_quotient), with step.alphabet_size.
  transitions={s:[step(s,a,t) for a in range(step.alphabet_size)] for s in states};nxt={ns for row in transitions.values() for _,ns in row}
  if len(nxt)>state_cap:return {'status':'CAPPED','clock':t,'states':len(nxt),'state_cap':state_cap}
  right={s:[step(s,a,t+1)[0] for a in range(step.alphabet_size)] for s in nxt}
  raw=np.zeros((n,n),dtype=bool)
  for row in transitions.values():
   for x,ns in row:raw[x,right[ns]]=True
  for b,length in enumerate(lengths):
   if t+1>=length:continue
   c=0 if t<switch else b;d=0 if t+1<switch else b;mat=maps.setdefault((c,d),np.zeros((n,n),dtype=bool));p=list(range(n)) if c==0 else chart(c);q=list(range(n)) if d==0 else chart(d);mat[np.ix_(p,q)]|=raw
  states=nxt
 return {'status':'COMPLETE','relations':maps,'final_states':len(states)}
