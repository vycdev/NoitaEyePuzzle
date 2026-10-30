#!/usr/bin/env python3
"""Independent consumer: only serialized physical tables, no domain or census imports."""
import collections,json,itertools,pathlib,sys,time
p=pathlib.Path(__file__).parent; data=json.loads((p/'generated/domain.json').read_text()); dest=pathlib.Path(sys.argv[1]); dest.mkdir(parents=True,exist_ok=True)
assert not list(dest.iterdir()); t=time.monotonic(); cells=collections.defaultdict(collections.Counter); exists=collections.defaultdict(collections.Counter); fixed=collections.defaultdict(collections.Counter)
def event(mode,k,r): return f'{mode}:K={k}:R={r}'
for machine in data['machines']:
 O=machine['outputs']; T=machine['transitions']; m=len(O[0]); result=collections.Counter()
 for mode in 'CD':
  # Branch at first update, keeping output-return flag until coalescence or censoring.
  states=collections.Counter()
  for a in range(m):
   for b in range(m):
    if a==b: continue
    u,v=T[0][a],T[0][b]
    if mode=='D' and u==v: result[event(mode,1,1)]+=1
    else: states[(u,v,0,1 if u==v else 'inf')]+=1
  last=6 if mode=='C' else 5
  for tick in range(1,last+1):
   nxt=collections.Counter()
   for (u,v,first,k),count in states.items():
    choices=((a,a) for a in range(m)) if mode=='C' else itertools.product(range(m),repeat=2)
    for a,b in choices:
     f=first or (tick if O[u][a]==O[v][b] else 0)
     U,V=T[u][a],T[v][b]
     if mode=='C' and f: result[event(mode,k,f)]+=count
     elif mode=='D' and U==V: result[event(mode,tick+1,f or tick+1)]+=count
     else: nxt[(U,V,f,k)]+=count
   states=nxt
  for (u,v,f,k),count in states.items(): result[event(mode,k if mode=='C' else 'inf',f or 'inf')]+=count
 cell=machine['cell']; cells[cell].update(result); exists[cell].update(result.keys())
 for name,count in result.items():
  if name.startswith('C:'):
   r=name.split('R=')[1]; fixed[cell][name]+=count*(1 if r=='inf' else m**(6-int(r)))
output={'cell_event_prefix_counts':cells,'cell_tuple_existence_counts':exists,'common_fixed_lag6_counts':fixed}
(dest/'census.json').write_text(json.dumps(output,sort_keys=True,indent=2)+'\n')
assert output==json.loads((p/'generated/census.json').read_text())
print('empty serialized physical-table rebuild PASS',time.monotonic()-t)
