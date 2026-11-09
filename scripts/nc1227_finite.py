"""Read-only reuse of pinned finite transport algebra, without prior module I/O."""
from nc1227_common import *
import signal
ns=globals()
for file,names in [('ck1225_transport.py',{'forest','affine_solutions','kernel','fits','assignments','permutation'}),('ck1225_factor.py',{'cube_count','factor_assignments'})]:
 nodes=[a for a in ast.parse((ROOT/'scripts'/file).read_text()).body if isinstance(a,(ast.FunctionDef,ast.ClassDef))and a.name in names];exec(compile(ast.Module(body=nodes,type_ignores=[]),file,'exec'),ns)
def key_for(maps,lens,q):
 comp=forest(maps,sum(lens));offsets=list(itertools.accumulate([0]+lens))[:-1];choices=[]
 singles=[]
 for c in comp:
  if len(c['nodes'])==1:singles+=c['nodes'];continue
  opts=[]
  for j,n in enumerate(lens):
   if any(sum(a*b for a,b in zip(row,q))%n for row in c['relations']):continue
   vals={g:sum(a*b for a,b in zip(v,q))%n for g,v in c['vectors'].items()}
   if len(set(vals.values()))!=len(vals):continue
   opts.append((j,vals))
  if not opts:return None
  choices.append((c,opts))
 choices.sort(key=lambda x:(len(x[1]),-len(x[0]['nodes'])));occ=[0]*len(lens);coords={};memo=set()
 def visit(i):
  if i==len(choices):return True
  state=i,tuple(occ)
  if state in memo:return False
  memo.add(state);c,opts=choices[i]
  for j,vals in opts:
   n=lens[j];old=occ[j]
   for shift in(range(n)if old else[(-min(vals.values()))%n]):
    positions={g:(v+shift)%n for g,v in vals.items()};mask=sum(1<<v for v in positions.values())
    if not mask&old:
     occ[j]|=mask;coords.update({g:offsets[j]+v for g,v in positions.items()})
     if visit(i+1):return True
     occ[j]=old
  return False
 if not visit(0):return None
 used=set(coords.values());free=iter(sorted(set(range(sum(lens)))-used))
 for g in singles:coords[g]=next(free)
 names=[None]*sum(lens)
 for g,z in coords.items():names[z]=g
 return dict(names=names,lens=lens,q=list(q),sign=[1]*len(maps))
def decide(obs,kind,V,cap=.2):
 V=set(V);maps=[]
 for row in obs:
  mp={};inv={}
  for g,h,c in row:
   if c in V:continue
   if(g in mp and mp[g]!=h)or(h in inv and inv[h]!=g):return False,None,'PARTIAL_BIJECTION'
   mp[g]=h;inv[h]=g
  maps.append(mp)
 if kind in ('IDENTITY','D83'):return None,None,'USE_OTHER_CHECKER'
 def expired(a,b):raise TimeoutError('FINITE_WALL_CAP')
 old=signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,cap)
 try:
  lenss={'C83':[[83]],'C41_42':[[41,42]],'C27_28_28':[[27,28,28]],'MULTIPLY':[[1,82]],'TWO_CYCLE':[[j,83-j]for j in range(1,42)]}[kind]
  for lens in lenss:
   ans=factor_assignments(maps,lens,cap_seconds=cap)
   if ans['admissible_count']:
    cube=ans['cubes'][0];n=len(maps);mods=ans['moduli'];parts=[cube[i*n:(i+1)*n]for i in range(len(mods))];q=[]
    for w in range(n):
     z=0;order=1
     for mod,part in zip(mods,parts):
      if mod==1:continue
      value=part[w]or 0;z+=order*((value-z)*pow(order,-1,mod)%mod);order*=mod
     q.append(z)
    key=key_for(maps,lens,q);assert key is not None
    return True,key,'EXACT_FINITE_FOREST_CRT_PACKING'
  return False,None,'EXACT_FINITE_FOREST_CRT_PACKING'
 except(TimeoutError,RuntimeError):return None,None,'FINITE_CAP'
 finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
