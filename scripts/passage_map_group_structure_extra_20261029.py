"""Completion witnesses, exact short power obstruction, optional chart bounds."""
import itertools,json,time,sys
from passage_map_group_structure_20261029 import ROOT,OUT,GEN,read,put,pin,clock

def compose(a,b):return {x:b[y] for x,y in a.items() if y in b} # apply a, then b

def complete(d,parts):
 p=dict(d)
 for c in parts:
  xs=sorted(set(c)-p.keys());ys=sorted(set(c)-set(p.values()))
  assert len(xs)==len(ys)
  p.update(zip(xs,ys))
 assert set(p)==set(range(83)) and len(set(p.values()))==83
 return [p[x] for x in range(83)]

def structure():
 clock('stage4 before union completion, cluster powers and chart bounds');H=read(OUT/'MAPS.json');obs=read(OUT/'EYE_STRUCTURE.json');parts=obs['components'];perms=[complete(dict(h['arrows']),parts) for h in H]
 assert all(p[x]==y for h,p in zip(H,perms) for x,y in h['arrows'])
 assert all(all((p[x] in c) for x in c) for p in perms for c in parts)
 # Independently BFS all generated permutation/inverse actions to verify orbit sets.
 adj=[set() for _ in range(83)]
 for p in perms:
  for x,y in enumerate(p):adj[x].add(y);adj[y].add(x)
 seen=set();orbits=[]
 for x in range(83):
  if x in seen:continue
  q=[x];seen.add(x)
  for y in q:
   for z in adj[y]:
    if z not in seen:q.append(z);seen.add(z)
  orbits.append(sorted(q))
 assert sorted(orbits)==sorted(parts)
 put(OUT/'INTRANSITIVE_COMPLETION.json',dict(component_sizes=list(map(len,parts)),components=parts,generators=perms,verified_all_arrows=True,verified_orbits=orbits,conclusion='An intransitive completion exists, with these exact orbits. Every completion orbit is a union of these components; completions may join them. This does not prove all completions intransitive or identify a full group.'))
 # Every coarsening of the union components is attainable by changes only to unused entries.
 base=perms[0];unused=next(x for x in parts[0] if x not in dict(H[0]['arrows']));u,v=[c[0] for c in parts if len(c)==1]
 def orbit_sizes(first):
  adj=[set() for _ in range(83)]
  for p in [first]+perms[1:]:
   for x,y in enumerate(p):adj[x].add(y);adj[y].add(x)
  seen=set();sizes=[]
  for x in range(83):
   if x in seen:continue
   q=[x];seen.add(x)
   for y in q:
    for z in adj[y]:
     if z not in seen:q.append(z);seen.add(z)
   sizes.append(len(q))
  return sorted(sizes,reverse=True)
 examples=[]
 for kind,sites in [('81+2',[u,v]),('82+1_fix35',[unused,u]),('82+1_fix28',[unused,v]),('83_transitive',[unused,u,v])]:
  p=base.copy();ys=[base[x] for x in sites]
  for i,x in enumerate(sites):p[x]=ys[(i+1)%len(sites)]
  assert len(set(p))==83 and all(p[x]==y for x,y in H[0]['arrows'])
  examples.append(dict(kind=kind,changed_generator=0,changed_entries=[[x,p[x]] for x in sites],orbit_sizes=orbit_sizes(p)))
 assert examples[-1]['orbit_sizes']==[83]
 put(OUT/'COMPLETION_COARSENINGS.json',dict(base='INTRANSITIVE_COMPLETION.json',examples=examples,conclusion='Every coarsening of81+1+1is attainable. The partial maps permit both transitive and intransitive groups; group type is not identified.'))
 C=[h for h in H if h['i']==1 and h['j']==2];assert sorted(h['offset'] for h in C)==[-25,5,10,40]
 comm=[];table=[]
 for a,b in itertools.combinations(C,2):
  aa,bb=dict(a['arrows']),dict(b['arrows']);ab=compose(aa,bb);ba=compose(bb,aa);xs=sorted(ab.keys()&ba.keys());bad=[dict(x=x,a_then_b=ab[x],b_then_a=ba[x]) for x in xs if ab[x]!=ba[x]]
  comm.append(dict(map_ids=[a['id'],b['id']],offsets=[a['offset'],b['offset']],joint_domain=len(xs),agreements=sum(ab[x]==ba[x] for x in xs),failures=bad))
 for a,b in itertools.product(C,repeat=2):
  d=compose(dict(a['arrows']),dict(b['arrows']));target=next((h for h in C if h['offset']==a['offset']+b['offset']),None)
  row=dict(offsets=[a['offset'],b['offset']],sum=a['offset']+b['offset'],composed_domain=len(d))
  if target:
   t=dict(target['arrows']);xs=sorted(d.keys()&t.keys());row.update(target_id=target['id'],compared=len(xs),agreements=sum(d[x]==t[x] for x in xs),failures=[dict(x=x,composition=d[x],direct=t[x]) for x in xs if d[x]!=t[x]])
  table.append(row)
 obstruction=any(r['failures'] for r in comm);assert obstruction
 put(OUT/'W1_E2_POWERS.json',dict(offsets=[-25,5,10,40],nominal_gcd_step=5,pure_power_status='UNSAT_BY_EXPLICIT_NONCOMMUTATION',conclusion='The four partial maps cannot be restrictions of powers of one permutation, for any exponents. In particular exponents[-5,1,2,8] and any common exponent shift fail. No stepping follows from the offsets.',commutation=comm,offset_addition_compositions=table,warning='This tests powers of one global permutation, not arrows between different context charts. A coset h*g^k or general chart model is a different hypothesis and need not commute. No inferred plaintext or cipher key.'))
 # Star-chart packing: one identity base and one permutation per compatible union.
 def conflict(a,b):
  d=dict(a);rev={y:x for x,y in d.items()}
  return any((x in d and d[x]!=y) or (y in rev and rev[y]!=x) for x,y in b)
 n=len(H);adj=[set() for _ in H]
 for i,j in itertools.combinations(range(n),2):
  if conflict(H[i]['arrows'],H[j]['arrows']):adj[i].add(j);adj[j].add(i)
 colors=[-1]*n
 def greedy():
  for _ in H:
   v=max((v for v in range(n) if colors[v]<0),key=lambda v:(len({colors[u] for u in adj[v] if colors[u]>=0}),len(adj[v])))
   used={colors[u] for u in adj[v]};colors[v]=next(k for k in range(n) if k not in used)
 greedy();upper=max(colors)+1;best=colors.copy();nodes=0;deadline=time.monotonic()+30
 def dfs(k):
  nonlocal nodes
  nodes+=1
  if time.monotonic()>deadline:raise TimeoutError
  avail=[v for v in range(n) if colors[v]<0]
  if not avail:return True
  v=max(avail,key=lambda v:(len({colors[u] for u in adj[v] if colors[u]>=0}),len(adj[v])))
  used={colors[u] for u in adj[v]};maxused=max(colors)+1
  for c in range(min(k,maxused+1)):
   if c in used:continue
   colors[v]=c
   if dfs(k):return True
   colors[v]=-1
  return False
 exact=True;minimum=upper
 for k in range(1,upper):
  colors[:]=[-1]*n
  try:ok=dfs(k)
  except TimeoutError:exact=False;break
  if ok:minimum=k;best=colors.copy();break
 charts=[]
 for c in range(max(best)+1):
  d={x:y for i,h in enumerate(H) if best[i]==c for x,y in h['arrows']};assert len(set(d.values()))==len(d);charts.append(complete(d,[list(range(83))]))
 assert all(charts[best[i]][x]==y for i,h in enumerate(H) for x,y in h['arrows'])
 put(OUT/'CHART_BOUNDS.json',dict(global_lower_bound=3,global_upper_bound=1+len(charts),lower_reason='With only two base permutations, every ratio is identity,h,or h^-1; these commute. The observed explicit noncommutation requires at least three.',star_classes=len(charts),star_coloring_proved_optimal=exact,star_coloring=best,chart_permutations=charts,nodes=nodes,scope='Minimum star-chart packing only; global optimum with arbitrary source/target charts is not proved. Identity base is chart0; map i is chart[color(i)+1] composed with identity inverse.',clock=clock('stage4 structural completion/power/chart checkpoint')))
 print('components',list(map(len,parts)),'power obstruction',obstruction,'chart bounds',3,1+len(charts))
if __name__=='__main__':structure()
