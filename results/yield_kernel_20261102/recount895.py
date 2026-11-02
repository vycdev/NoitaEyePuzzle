"""Separate recount. No production census, bin, forecast or label functions."""
import itertools,json,collections
def independent(pt,S,tree):
 bins=[0]*5;depths=[[0]*6 for _ in range(5)]
 forks={(a,b):f for a,b,f in tree}
 for a,b in itertools.combinations(range(9),2):
  f=forks[a,b]
  for lag in range(1,65):
   at=f+lag;d=0
   for t in range(at,f,-1):
    if pt[a][t]!=pt[b][t]:break
    d+=1
   bb=next(j for j,end in enumerate((4,8,16,32,64))if lag<=end)
   depths[bb][min(5,d)]+=1;bins[bb]+=int(S[a][at]==S[b][at])
 return depths,bins
def probe_depth(row,forward=False):
 at=row['at'];p,q=row['pt'];d=0
 if forward:
  for i in range(at,len(p)):
   if p[i]!=q[i]:break
   d+=1
 else:
  for i in range(at,row['fork'],-1):
   if p[i]!=q[i]:break
   d+=1
 return min(d,5)
def rebuild(path,machine):
 counts=collections.defaultdict(lambda:[[[0,0]for _ in range(6)]for _ in range(5)])
 rows=0
 for line in path.open():
  r=json.loads(line)
  if r['machine']!=machine:continue
  lag=r['at']-r['fork'];b=next(j for j,end in enumerate((4,8,16,32,64))if lag<=end);d=probe_depth(r)
  assert d==r['depth'] and b==r['bin']
  v=counts[str(r['A'])][b][d];v[0]+=int(r['S'][0][r['at']]==r['S'][1][r['at']]);v[1]+=1;rows+=1
 return dict(counts=dict(counts),rows=rows)
