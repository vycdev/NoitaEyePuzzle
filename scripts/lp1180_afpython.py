"""Separate exact Python Hall decoder used only for development cross-checks."""
from lp1180_model import *
def decode(cfg,ct,crib=None,seconds=110):
 start=time.monotonic();nodes=0
 def check():
  if time.monotonic()-start>seconds:raise TimeoutError
 def obs(key,b,lo,hi,d):
  for t in range(lo,hi):
   j=(t if t<49 else t-ALIGN[b]+key['offsets'][b])%key['period'];T=tab(key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],b,t>=49,j);a=crib[b][t] if crib and b<len(crib) and t<len(crib[b]) else -1;d[ct[b][t]]&=sum(1<<v for v in T) if a is None or a<0 else 1<<T[a]
   if not d[ct[b][t]]:return None
  return d if matching(d) is not None else None
 def visit(key,b,d):
  nonlocal nodes
  check();nodes+=1
  if b==len(ct):return key.copy()|dict(offsets=key['offsets'].copy()),matching(d)
  if len(ct[b])<=49:return visit(key,b+1,d)
  for o in cfg['body_offsets'][b]:
   key['offsets'][b]=o;dd=obs(key,b,49,len(ct[b]),d.copy())
   if dd is not None:
    x=visit(key,b+1,dd)
    if x:return x
  return None
 try:
  for P,k,u,e,c in itertools.product(cfg['periods'],cfg['ranks'],cfg['multipliers'],cfg['powers'],cfg['shifts']):
   check();key=dict(period=P,rank=k,multiplier=u,power=e,shift=c,offsets=[0]*9);d=[ALL]*83
   for b,row in enumerate(ct):
    d=obs(key,b,0,min(49,len(row)),d)
    if d is None:break
   if d is None:continue
   x=visit(key,0,d)
   if x:
    key,q=x;sig=[q.index(v) for v in range(83)];pt=[]
    for b,row in enumerate(ct):
     rr=[]
     for t,g in enumerate(row):
      j=(t if t<49 else t-ALIGN[b]+key['offsets'][b])%P;rr.append(tab(P,k,u,e,c,b,t>=49,j).index(q[g]))
     pt.append(rr)
    assert replay(cfg,key,sig,pt)==ct;return dict(status='SAT',key=key,sigma=sig,plaintext=pt,nodes=nodes)
 except TimeoutError:return dict(status='CAPPED')
 return dict(status='UNSAT')
if __name__=='__main__':write(sys.argv[2],decode(**read(sys.argv[1])))
