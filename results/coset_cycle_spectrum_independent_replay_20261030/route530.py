import copy, json, hashlib, itertools, time
from pathlib import Path
import study530 as s
P=Path(__file__).resolve().parent

def packet(m,n):
 A=s.arrows(m); adj={}
 for i,x,y in A:
  u=('s',x);v=('o',y)
  adj.setdefault(u,[]).append((v,i,x,y,1));adj.setdefault(v,[]).append((u,i,x,y,-1))
 seen=set(); out=[]
 for root in sorted(adj):
  if root in seen: continue
  paths={root:[]}; q=[root];seen.add(root)
  for u in q:
   for v,i,x,y,sign in adj[u]:
    if v not in paths: paths[v]=paths[u]+[[i,x,y,sign]]; seen.add(v);q.append(v)
  vals={v:sum(a[3]*s.K[a[0]] for a in path) for v,path in paths.items()}
  vs=sorted(paths); eliminated={}; good=[]
  for d in range(1,n+1):
   witness=None
   for u in vs:
    for v,i,x,y,sign in adj[u]:
     if (vals[u]+sign*s.K[i]-vals[v])%d:
      witness={'type':'edge','a':list(u),'b':list(v),'edge':[i,x,y,sign]};break
    if witness: break
   if witness is None:
    for ai,u in enumerate(vs):
     for v in vs[ai+1:]:
      if u[0]==v[0] and (vals[u]-vals[v])%d==0:
       witness={'type':'site' if u[0]=='s' else 'output','a':list(u),'b':list(v)};break
     if witness:break
   if witness: eliminated[str(d)]=witness
   else: good.append(d)
  out.append({'root':list(root),'paths':[[list(v),p] for v,p in sorted(paths.items())], 'admissible':good,'eliminated':eliminated})
 return {'arrows':[list(a) for a in A], 'n':n,'components':out}
def verify(m,p):
 A=set(s.arrows(m)); assert p['arrows']==[list(a) for a in s.arrows(m)]
 n=p['n']; expected=s.comps(m); assert len(expected)==len(p['components'])
 for c,ref in zip(p['components'],expected):
  root=tuple(c['root']); paths={tuple(v):path for v,path in c['paths']}; assert set(paths)==set(ref[0]) and root in paths
  vals={}
  for v,path in paths.items():
   cur=root; total=0
   for i,x,y,sign in path:
    assert (i,x,y) in A and sign in (-1,1)
    a=('s',x);b=('o',y)
    assert cur==(a if sign==1 else b)
    cur=b if sign==1 else a; total+=sign*s.K[i]
   assert cur==v; vals[v]=total
  assert sorted(c['admissible']+[int(d) for d in c['eliminated']])==list(range(1,n+1))
  for dstr,w in c['eliminated'].items():
   d=int(dstr); a=tuple(w['a']); b=tuple(w['b']); assert a in vals and b in vals
   if w['type']=='edge':
    i,x,y,sgn=w['edge']; assert (i,x,y) in A and sgn in (-1,1)
    assert (a,b)==((('s',x),('o',y)) if sgn==1 else (('o',y),('s',x)))
    assert (vals[a]+sgn*s.K[i]-vals[b])%d
   else:
    assert a!=b and a[0]==b[0]=={'site':'s','output':'o'}[w['type']]
    assert (vals[a]-vals[b])%d==0
  assert c['admissible']==list(s.spec_component(ref,n))
 return True
def numerical(p):
 return 'components=%d; survivors=%s; eliminated=%s' % (len(p['components']), [len(c['admissible']) for c in p['components']], [len(c['eliminated']) for c in p['components']])
def route(m,n):
 p=packet(m,n); raw=json.dumps(p,sort_keys=True); rebuilt=json.loads(raw);verify(m,rebuilt); return {'packet':rebuilt,'sha256':hashlib.sha256(raw.encode()).hexdigest(),'prose':numerical(rebuilt)}
def compare(m,r):
 p=r['packet']; raw=json.dumps(p,sort_keys=True); assert r['sha256']==hashlib.sha256(raw.encode()).hexdigest(); verify(m,p); assert r['prose']==numerical(p)
def rehearse():
 strict=tuple(tuple(enumerate(a)) for a in ((0,1,2),(0,2,1),(0,1,2),(0,2,1)))
 legal=tuple(tuple((x,x) for x in range(3)) for _ in range(4)); isolated=(((0,1),),(),(),())
 for m in (strict,legal,isolated): compare(m,route(m,3))
 r=route(strict,3); tests={}
 def reject(name,mut):
  b=copy.deepcopy(r); mut(b); raw=json.dumps(b['packet'],sort_keys=True); b['sha256']=hashlib.sha256(raw.encode()).hexdigest()
  try: compare(strict,b)
  except (AssertionError,KeyError,ValueError,IndexError): tests[name]=True; return
  raise AssertionError(name)
 def pathsign(b):
  paths=b['packet']['components'][0]['paths']; next(p for v,p in paths if p)[0][3]*=-1
 reject('rehashed_path_sign',pathsign)
 reject('missing_edge',lambda b:b['packet']['arrows'].pop())
 reject('false_elimination',lambda b:next(iter(next(c for c in b['packet']['components'] if c['eliminated'])['eliminated'].values())).update({'type':'site','a':['s',0],'b':['s',0]}))
 reject('false_survivor',lambda b:b['packet']['components'][0]['admissible'].append(1))
 reject('identity',lambda b:b['packet']['components'][0].update({'root':['s',99]}))
 reject('prose',lambda b:b.update({'prose':'altered'}))
 return {'mutation_rejections':tests,'legal_and_strict_and_isolated':'pass','serialization_hash':'sha256 canonical JSON'}
if __name__=='__main__':
 (P/'REHEARSAL.json').write_text(json.dumps(rehearse(),sort_keys=True,indent=2)+'\n')
