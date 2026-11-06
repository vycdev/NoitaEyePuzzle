"""Exact exhaustive interval partition, independent of solver heuristics."""
import re

def variables(kind):
 if kind=='labels':return ['initial'+str(c)for c in range(83)]
 return [f'e{a}_{pool}_{j}'for a in range(27)for pool in [1,2]for j in range(6)]
def roots():return [dict(origin=i,path=[],depth=0)for i in range(83)]
def split(cube,kind):
 names=variables(kind);path=cube['path'];bounds={v:[0,82]for v in names}
 for v,lo,hi in path:
  assert v in bounds and 0<=lo<=hi<=82
  bounds[v]=[max(bounds[v][0],lo),min(bounds[v][1],hi)]
 for v in names:
  lo,hi=bounds[v]
  if lo==hi:continue
  mid=(lo+hi)//2
  return [dict(origin=cube['origin'],path=path+[[v,a,b]],depth=cube['depth']+1)for a,b in [(lo,mid),(mid+1,hi)]]
 return []
def contains(cube,values):return values['origin']==cube['origin']and all(lo<=values[v]<=hi for v,lo,hi in cube['path'])
def witness_values(k):
 out={'origin':k['read'][0]};out.update({'initial'+str(c):k['D'].index(c)for c in range(83)})
 for a,row in enumerate(k['swaps']):
  for pool,pairs in [(1,row[:3]),(2,row[3:])]:
   pairs=sorted([sorted(z)for z in pairs])
   for j,v in enumerate(sum(pairs,[])):out[f'e{a}_{pool}_{j}']=v
 return out

def apply(s,Z,cube,bindings=None):
 assert 0<=cube['origin']<83;s.add(Z.Int('origin')==cube['origin'])
 for v,lo,hi in cube['path']:
  assert re.fullmatch(r'(initial[0-9]+|e[0-9]+_[12]_[0-5])',v)and 0<=lo<=hi<=82
  expr=(bindings or {}).get(v,Z.Int(v));s.add(expr>=lo,expr<=hi)
