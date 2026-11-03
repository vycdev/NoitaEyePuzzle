"""Sealed serial calls and exact clock-solver input adapter."""
from tone975_source import *
import copy
OLD=ROOT/'results/struct_actions_970_20261103'

def plan(p):
 lens=list(map(len,p['cipher']));off=[sum(lens[:i]) for i in range(len(lens))];ds=list(range(sum(lens)))
 def root(x):
  while ds[x]!=x:ds[x]=ds[ds[x]];x=ds[x]
  return x
 def join(x,y):
  x,y=root(x),root(y);ds[max(x,y)]=min(x,y)
 for i,j,f in p.get('tree',[]):
  for t in range(f):join(off[i]+t,off[j]+t)
 for h in p.get('passages',[]):
  for t in range(h['length']):join(off[h['i']]+h['start']+t,off[h['j']]+h['other_start']+t)
 ids={};cc=[]
 for x in range(sum(lens)):
  r=root(x)
  if r not in ids:ids[r]=len(ids)
  cc.append(ids[r])
 return cc,[(off[i]+f,off[j]+f) for i,j,f in p.get('tree',[])]

def native(path,p,cap,seed=975100000,fixed=None):
 fixed=fixed or {};cc,neq=plan(p);crib=copy.deepcopy(p['crib']);flat=sum(crib,[]);known={}
 for c,v in zip(cc,flat):
  if v>=0:
   if c in known and known[c]!=v:raise ValueError('conflicting passage crib')
   known[c]=v
 flat=[known.get(c,-1) for c in cc];i=0
 for b in range(len(crib)):
  n=len(crib[b]);crib[b]=flat[i:i+n];i+=n
 native_input(path,p,crib,0,cap,seed,fixed)
 with Path(path).open('a') as f:
  f.write(' '.join(map(str,cc))+'\n'+str(len(neq))+'\n')
  for x,y in neq:f.write(f'{x} {y}\n')

def run(tag,p,cap,fixed=None,seed=975100000):
 assert used()+cap+2<10800
 inp=G/'inputs'/f'{tag}.json';txt=G/'inputs'/f'{tag}.txt';write(inp,p);native(txt,p,cap,seed,fixed)
 x=run_native(tag,txt,cap)
 write(G/'outputs'/f'{tag}.INPUT.json',dict(packet=pin(inp),fixed=bool(fixed)))
 return x

def grade(p,x,answer=None):
 valid=False;correct=0;total=sum(map(len,p['cipher']))
 if x.get('key'):
  k=x['key'];pt=x['plaintext'];legal(k);family_legal(0,k)
  assert encrypt(k,pt)==p['cipher'] and decode(k,p['cipher'])==pt
  assert all(v<0 or pt[b][t]==v for b,r in enumerate(p['crib']) for t,v in enumerate(r))
  cc,neq=plan(p);flat=sum(pt,[]);seen={}
  for c,v in zip(cc,flat):
   assert c not in seen or seen[c]==v;seen[c]=v
  assert all(flat[x]!=flat[y] for x,y in neq)
  valid=True
  if answer:correct=sum(x==y for a,b in zip(answer,pt) for x,y in zip(a,b))
 return dict(status=x['status'],seconds=x['seconds'],nodes=x.get('nodes'),valid=valid,correct=correct,total=total,recovered=valid and correct/total>=.98,equivalence=valid)

if __name__=='__main__':
 p=read(OLD/'generated/inputs/P_TIED_ONE_0.json');a=read(OLD/'generated/answers/P_TIED_ONE_0.json');p['crib']=a['source']['pt']
 x=run('DEV_full0',p,60);print(grade(p,x,a['source']['pt']),flush=True)
