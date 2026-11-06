"""Unchanged1131 complete finite key census in owned paths."""
from em1133_literal2 import *
import ctypes,numpy as np
def census(model,ct,label,n=83,A=27,switch=49,cap=30,keep_text=True):
 clock('consumer_before',model=model,label=label);start=time.monotonic();solutions=[];tested=0;complete=True
 for k in range(4):
  for u in range(1,n):
   if math.gcd(u,n)!=1:continue
   for v in range(n):
    if tested%128==0 and time.monotonic()-start>=cap:complete=False;break
    tested+=1;key=[k,u,v];pt=decode(model,key,ct,n,A,switch)
    if pt is not None:solutions.append(dict(key=key,plaintext=pt))
   if not complete:break
  if not complete:break
 op=G/f'outputs/{label}.json';write(op,dict(status='COMPLETE' if complete else 'CAPPED',model=model,tested=tested,keys=len(solutions),solutions=solutions,seconds=time.monotonic()-start))
 rec=dict(status='COMPLETE' if complete else 'CAPPED',model=model,tested=tested,keys=len(solutions),seconds=time.monotonic()-start,cap=cap,output=pin(op));write(G/f'outputs/{label}.call.json',rec)
 with (R/'CALLS1133.jsonl').open('a') as f:f.write(json.dumps(dict(label=label,**rec))+'\n')
 return rec,solutions if keep_text else None
