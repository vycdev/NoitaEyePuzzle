"""Sound forward/backward clock automata, sharing physical unary domains."""
from lt1105_facts import *

def propagate(m,ct,facts=None,cap=5,supplied=None):
 start=time.monotonic();n=m['n'];facts={(b,t) for b,row in enumerate(ct) for t in range(len(row))} if facts is None else set(map(tuple,facts));domains={ct[b][t]:set(range(n)) for b,t in facts}
 if supplied is not None:
  for y in domains:domains[y]={supplied.index(y)}
 lengths=[max((t for bb,t in facts if bb==b),default=-1)+1 for b in range(len(ct))];maxlen=max(lengths,default=0);tm=tick_masks(n,tuple(m['bank']),tuple(m['R']),max(136,maxlen));matrices=[]
 for b,h in enumerate(lengths):
  p=charts(n,tuple(m['bank']),m['switch'],b);iv=[p.index(x) for x in range(n)];body=[]
  for t in range(h):body.append([tm[((iv[x] if t>=m['switch'] else x)-t)%n] for x in range(n)])
  matrices.append(body)
 passes=0;removed=0
 while True:
  if time.monotonic()-start>=cap:return dict(status='UNRESOLVED',domains=domains,passes=passes,removed=removed,seconds=time.monotonic()-start)
  changed=False;passes+=1
  for b,h in enumerate(lengths):
   if not h:continue
   masks=[];F=[1];allk=(1<<(h+1))-1
   for t in range(h):
    zero=one=0
    if (b,t) in facts:
     for x in domains[ct[b][t]]:a,c=matrices[b][t][x];zero|=a;one|=c
    else:zero=one=allk
    masks.append((zero,one));F.append((F[-1]&zero)|((F[-1]&one)<<1))
    if not F[-1]:return dict(status='DEAD',domains=domains,passes=passes,removed=removed,seconds=time.monotonic()-start,contradiction=dict(body=b,position=t,kind='no_forward_tick_path'))
   B=[0]*(h+1);B[h]=allk
   for t in range(h-1,-1,-1):
    zero,one=masks[t];B[t]=(B[t+1]&zero)|((B[t+1]>>1)&one)
   assert B[0]&1
   for t in range(h):
    if (b,t) not in facts:continue
    y=ct[b][t];keep=set();f0=F[t]&B[t+1];f1=F[t]&(B[t+1]>>1)
    for x in domains[y]:
     zero,one=matrices[b][t][x]
     if (f0&zero) or (f1&one):keep.add(x)
    if not keep:return dict(status='DEAD',domains=domains,passes=passes,removed=removed,seconds=time.monotonic()-start,contradiction=dict(body=b,position=t,glyph=y,kind='empty_physical_domain'))
    if keep!=domains[y]:removed+=len(domains[y])-len(keep);domains[y]=keep;changed=True
  if not changed:return dict(status='ARC_CONSISTENT',domains=domains,passes=passes,removed=removed,seconds=time.monotonic()-start)


def compact_propagation(m,ct,facts=None,cap=5):
 o=propagate(m,ct,facts,cap);return {k:v for k,v in o.items() if k!='domains'}
