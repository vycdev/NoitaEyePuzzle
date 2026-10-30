import itertools as it,json
from check import factors, forward
from controls import inverse
from workflow import make,legal,orbit,key
for n,a in [(5,2),(6,2),(6,3)]:
 for lf in (0,1):
  f=make(n,a,lf,372000000+100*n+10*a+lf);assert legal(f); orbit(f)
  bad=dict(f,d=[0]*n);assert not legal(bad)
  bad=dict(f,t=[list(range(n))]*a);assert not legal(bad)
# Deliberately wrong permanent guard and update-before-emission replays.
def wrong(k,w,which):
 d,r,s,u=k;d=list(d);prev=None;h=[];out=[];q=next(i for i in range(len(d)) if i not in r)
 for x in w:
  if which=='update_first':d=[d[u[x][i]] for i in range(len(d))]
  if prev is not None and d.index(prev) in r:
   i=d.index(prev);d[i],d[q]=d[q],d[i]
   if which!='permanent':
    deck=d.copy();d[i],d[q]=d[q],d[i]
   else:deck=d
  else:deck=d
  prev=deck[r[(sum(h)-x)%len(r)]];out.append(prev)
  if which!='update_first':d=[d[u[x][i]] for i in range(len(d))]
  h=(h+[x])[-3:]
 return tuple(out)
witness={}
for k in factors(4,2,False):
 for w in it.product(range(2),repeat=5):
  good=forward(k,w,1)
  for kind in ('permanent','update_first'):
   if good!=wrong(k,w,kind):witness[kind]=True
  if len(witness)==2:break
 if len(witness)==2:break
assert len(witness)==2
print(json.dumps({'invalid_keys_rejected':12,'six_full_orbits':True,'wrong_order_and_guard_restoration_detected':witness}))
