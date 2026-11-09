"""New necessary filter written for1219; no historical root code imported.

A naming variable X[g] is the physical site named by glyph g. Unary domains
contain every reachable emission. Copied-core arcs enforce X[h]=T_b T_a^-1 X[g].
Arc consistency and a maximum bipartite matching only remove impossible names;
survival is a relaxation, never a claim of full legal decoding.
"""
from ic1219_models import atlas,chart,context,advance,boundaries,local
from ic1219_common import *
COPIES=[(a,b) for group in (range(3),range(3,9)) for a,b in itertools.combinations(group,2)]

@lru_cache(None)
def host_states(i,n):
 # Independently specified unmodified1216 laws used only by the red-team screen.
 def cls(a):return 2 if a==26 else 0 if ABC[a] in 'aeiouy' else 1
 states={0}
 for _ in range(n):
  if i==10:states={3*cls(a)+s//3 for s in states for a in range(27)}
  elif i==6:states={3*(1-s//3)+(s%3+(1 if s//3==0 else -1)*(cls(a)+1))%3 for s in states for a in range(27)}
  else:raise ValueError(i)
 return states

@lru_cache(None)
def occupied(index,law,key,n,kind,b):
 if law=='HOST':
  ss=host_states(index,n);qs={(s//3-s%3)%3 if index==10 else s%3 for s in ss}
 else:
  ss={0}
  for _ in range(n):ss={a%3 for s in ss for a in range(27)} if law=='CARRY' else {3*(a%3)+s//3 for s in ss for a in range(27)}
  qs={s%3 for s in ss} if law=='CARRY' else {(s//3+2*(s%3)+(s//3*(s%3) if law=='BILINEAR9' else (s%3)**2))%3 for s in ss}
 aa=atlas(index,key,n);sites={aa[3*a+q if index%2==0 else a+27*q] for a in range(27) for q in qs}
 return frozenset(chart(kind,b)[z] for z in sites) if kind else frozenset(sites)

def hall(dom):
 """Breadth-first augmenting paths, separate from the old recursive matcher."""
 inverse={};assignment={}
 for start in sorted(dom,key=lambda g:len(dom[g])):
  todo=collections.deque([start]);parent={start:None};path={};free=None
  while todo and free is None:
   g=todo.popleft()
   for site in sorted(dom[g]):
    if site not in inverse:free=(g,site);break
    h=inverse[site]
    if h not in parent:parent[h]=g;path[h]=site;todo.append(h)
  if free is None:return None,dict(unmatched=start,glyphs=sorted(parent),union=sorted(set().union(*(dom[g] for g in parent))))
  g,z=free
  while True:
   inverse[z]=g;assignment[g]=z
   if parent[g] is None:break
   z=path[g];g=parent[g]
 return assignment,None

def copy_arcs(d,ct):
 arcs=[]
 for a,b in COPIES:
  left=ct[a][ALIGN[a]:ALIGN[a]+34];right=ct[b][ALIGN[b]:ALIGN[b]+34];mapping={};inv={}
  for off,(g,h) in enumerate(zip(left,right)):
   if (g in mapping and mapping[g]!=h) or (h in inv and inv[h]!=g):return None,dict(constraint='COPY_NOT_ISOMORPHIC',bodies=[a,b],offset=off,glyphs=[g,h])
   mapping[g]=h;inv[h]=g
  ta=chart(d['chart'],a);tb=chart(d['chart'],b);ia=[0]*83
  for z,v in enumerate(ta):ia[v]=z
  perm=tuple(tb[ia[v]] for v in range(83));ip=[0]*83
  for z,v in enumerate(perm):ip[v]=z
  for g,h in mapping.items():arcs.append((g,h,perm,tuple(ip),a,b))
 return arcs,None

def keyroot(d,key,ct,arcs=None):
 dom={g:set(range(83)) for row in ct for g in row}
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   kind=d.get('chart','') if t>=ALIGN[b] else '';im=occupied(d['index'],d.get('law','HOST'),key,local(b,t),kind,b);dom[g].intersection_update(im)
   if not dom[g]:return dict(status='REJECTS',key=key,constraint='UNARY_EMPTY_NAME',body=b,cell=t,glyph=g),dom
 if arcs is not None:
  changed=True
  while changed:
   changed=False
   for g,h,p,ip,a,b in arcs:
    oldg=dom[g];oldh=dom[h]
    if g==h:newg={z for z in oldg if p[z]==z};newh=newg
    else:newg={z for z in oldg if p[z] in oldh};newh={z for z in oldh if ip[z] in oldg}
    if not newg or not newh:return dict(status='REJECTS',key=key,constraint='COPY_PREDICTED_MAP_EMPTY',bodies=[a,b],glyphs=[g,h]),dom
    if newg!=oldg or newh!=oldh:changed=True;dom[g]=newg;dom[h]=newh
 names,bad=hall(dom)
 if names is None:return dict(status='REJECTS',key=key,constraint='HALL_NAME_FAILURE',witness=bad),dom
 return dict(status='SURVIVES',key=key,minimum_name_domain=min(map(len,dom.values())),inverse_names=names),dom

def root(d,ct,all_keys=False):
 tick=time.monotonic();arcs=None
 if 'chart' in d:
  arcs,error=copy_arcs(d,ct)
  if error:return dict(status='REJECTS',seconds=time.monotonic()-tick,keys_tested=0,rows=[error|dict(status='REJECTS')],complete_exclusion=True)
 rows=[]
 for k in d['orientation_keys']:
  r,_=keyroot(d,k,ct,arcs);rows.append(r)
  if r['status']=='SURVIVES' and not all_keys:break
 ok=any(x['status']=='SURVIVES' for x in rows)
 return dict(status='SURVIVES' if ok else 'REJECTS',seconds=time.monotonic()-tick,keys_tested=len(rows),rows=rows,complete_exclusion=not ok)

def load_packets():
 pins=read(R/'PINS1219.json')['pins'];raw=next(x for x in pins if x['path'].endswith('cd1186/inputs/eye_cached.json'));assert pin(raw['path'])==raw;x=read(raw['path']);out=[('Eye',x.get('ct',x.get('ciphertext')))]
 for kind in ('PFXWORD7','PFXCOUNT7'):
  for j in range(4):
   name=f'Eye_{kind}_parent{j}';p=next(p for p in pins if p['path'].endswith('/'+name+'.json'));assert pin(p['path'])==p;out.append((name,read(p['path'])['ct']))
 assert all(list(map(len,ct))==L for _,ct in out);return out
