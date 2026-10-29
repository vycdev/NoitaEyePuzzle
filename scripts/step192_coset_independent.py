import sys,json,itertools,hashlib
from pathlib import Path
sys.path.insert(0,'scripts')
import step192_coset as A
R=A.R; K=A.K
# Independent dictionary path propagation, including empty domains and reversed actions.
def independent(ms):
 ds=[]
 for i in range(4):
  for j in range(4):
   if i==j:continue
   reverse={v:k for k,v in ms[i].items()}
   d={x:reverse[y] for x,y in ms[j].items() if y in reverse}
   if d:ds.append((str(i+1)+str(j+1),K[j]-K[i],d))
 found=[]; words=zero=points=comm=commpts=0
 def walk(ids,s,relation):
  nonlocal words,zero,points
  if not relation:return
  words+=1
  if s==0:
   zero+=1;points+=len(relation)
   for x,y in relation.items():
    if x!=y:found.append((len(ids),ids,x,y))
  if len(ids)==4:return
  for name,e,d in ds:
   walk(ids+(name,),s+e,{x:d[y] for x,y in relation.items() if y in d})
 for name,e,d in ds:walk((name,),e,d)
 for na,ea,a in ds:
  for nb,eb,b in ds:
   path=a
   for d in (b,{v:k for k,v in a.items()},{v:k for k,v in b.items()}): path={x:d[y] for x,y in path.items() if y in d}
   comm+=1;commpts+=len(path)
   for x,y in path.items():
    if x!=y:found.append((4,(na,nb,na[::-1],nb[::-1]),x,y))
 cycle=[(name,e,x) for name,e,d in ds if e%83 for x,y in d.items() if x==y]
 return {'certificate_exists':bool(found),'shortest':min(found) if found else None,'cycle_exists':bool(cycle),'counts':{'words':words,'zero_words':zero,'zero_domain_points':points,'commutators':comm,'commutator_domain_points':commpts}}
def target():
 p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/passage_map_group_structure_20261029/MAPS.json');assert hashlib.sha256(p.read_bytes()).hexdigest()=='e8ba8dbac7293e7adb1cb81c9c04c9e79966b3791e0d281429eddf9c83f132cc'
 objs=[]
 with p.open() as f:
  depth=0;buf=[];quoted=False;esc=False;index=-1
  while len(objs)<4:
   c=f.read(1);assert c
   if depth==0:
    if c=='{':depth=1;index+=1;buf=['{'] if index else []
    continue
   if index:buf.append(c)
   if quoted:
    if esc:esc=False
    elif c=='\\':esc=True
    elif c=='"':quoted=False
   elif c=='"':quoted=True
   elif c=='{':depth+=1
   elif c=='}':
    depth-=1
    if depth==0 and index:objs.append(json.loads(''.join(buf)))
 return [dict(o['arrows']) for o in sorted(objs,key=lambda o:o['offset'])]
# Reconstruct fresh source choices and compare full general and cycle classifications.
checks=0
for name in ('pilot','main','cycle'):
 packets=json.loads((R/'generated'/f'{name}.json').read_text())
 for p in packets:
  if 'h' in p:
   ms=A.maps(p['h'],p['g'],p['domains'])
   if name=='cycle':
    x=0; seen=set()
    while x not in seen:seen.add(x);x=p['g'][x]
    assert x==0 and len(seen)==83
  else:ms=[{int(k):v for k,v in d.items()} for d in p['maps']]
  z=A.engine(ms);q=independent(ms)
  assert bool(z['certificate'])==q['certificate_exists'] and bool(z['cycle'])==q['cycle_exists'] and z['counts']==q['counts'];checks+=1
q=independent(target()); saved=json.loads((R/'TARGET.json').read_text());assert not q['certificate_exists'] and not q['cycle_exists'] and q['counts']==saved['counts']
(R/'INDEPENDENT.json').write_text(json.dumps({'synthetic_sets_checked':checks,'all_32_cycle_permutations_verified':True,'target':q,'timing':'independent checker authored after target screen; no target-driven change to frozen engine or decision'},indent=2)+'\n')
