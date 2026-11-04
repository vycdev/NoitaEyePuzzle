"""Independent physical positions; extends the pinned 1032 root checker."""
from cr1033_common import *
@functools.lru_cache(None)
def geometry(model,n,a,x,k):
 u=(7 if a==30 else 2)if model=='READLACE'else 1
 rs=[2*((u*z+k)%a)for z in range(a)];sites=[3*z for z in range(a)]if a<=27 else[n*z//a for z in range(a)]
 chart=[-1]*n
 for p,r in zip(sites,rs):chart[p]=r
 remain=iter(p for p in range(n)if p not in rs)
 for p in range(n):
  if chart[p]<0:chart[p]=next(remain)
 bank=[p for p in range(n)if p%2==0 and p<2*a];reserve=[p for p in range(n)if p not in bank];moves=[]
 if model=='RESERVEWEAVE':reserve=[v for i,v in enumerate(reserve)if i%2==0]+[v for i,v in enumerate(reserve)if i%2]
 for z in range(a):
  b=(z+k)%a;back=list(range(n))
  if b and not(model=='SPACECAST'and z==a-1):
   for i,p in enumerate(reserve):back[p]=reserve[(i-3*b-x)%len(reserve)]
   if model=='HINGESELECT':
    count=2+(b+x)%(a-1)
    for i,p in enumerate(bank[:count]):back[p]=bank[count-i-1]
   else:
    for i,p in enumerate(bank):back[p]=bank[(i-b-x)%a]
  moves.append(tuple(back[(p-1)%n]if model=='PRETURN'else(back[p]-1)%n for p in range(n)))
 return rs,chart,moves
def physical(model,n,a,w,q,text=None,ct=None):
 assert len(w)==4 and w[2:]==[0,0]and all(0<=v<a for v in w[:2])and sorted(q)==list(range(n))
 assert(text is None)!=(ct is None)
 rs,chart,moves=geometry(model,n,a,*w[:2]);out=[];decoded=[]
 for body in(text if text is not None else ct):
  pos=[chart[v]for v in q];plain=[];enc=[]
  for v in body:
   if text is None:
    if pos[v]not in rs:raise ValueError('card outside reader bank')
    z=rs.index(pos[v])
   else:z=v
   enc.append(pos.index(rs[z]));plain.append(z);pos=[moves[z][p]for p in pos]
  decoded.append(plain);out.append(enc)
 return decoded,out
def forced_root(model,p,x,k):
 rs,chart,moves=geometry(model,p['n'],p['a'],x,k);n=p['n'];q=[-1]*n;owner=[-1]*n;positions=[list(range(n))for _ in p['ct']];cursors=[0]*len(positions);changed=True
 while changed:
  changed=False
  for j in reversed(range(len(positions))):
   while cursors[j]<len(p['ct'][j]):
    t=cursors[j];g=p['ct'][j][t];pos=positions[j]
    if t<len(p['cr'][j]):
     z=p['cr'][j][t];origin=pos.index(rs[z])
     if(q[g]>=0 and q[g]!=origin)or(owner[origin]>=0 and owner[origin]!=g):return False
     q[g]=origin;owner[origin]=g
    elif q[g]>=0:
     site=pos[q[g]]
     if site not in rs:return False
     z=rs.index(site)
    else:break
    positions[j]=[moves[z][v]for v in pos];cursors[j]+=1;changed=True
 return True
def grade(model,p,w,q,ans):
 try:
  text,enc=physical(model,p['n'],p['a'],w,q,ct=p['ct']);original=physical(model,p['n'],p['a'],ans['w'],ans['q'],text=ans['text'])[1]
  selected=physical(model,p['n'],p['a'],w,q,text=text)[1];total=sum(map(len,text));correct=sum(x==y for b,c in zip(text,ans['text'])for x,y in zip(b,c));cert=enc==original==selected==p['ct']
  return dict(correct=correct,total=total,certified=cert,reencrypts=selected==p['ct'],owner_pass=cert and 100*correct>=98*total,certificate='EXACT'if correct==total else'TWO_COMPLETE_LEGAL_KEYS',text_sha256=digest(text))
 except(ValueError,AssertionError):return dict(correct=0,total=sum(map(len,p['ct'])),owner_pass=False,certified=False)
