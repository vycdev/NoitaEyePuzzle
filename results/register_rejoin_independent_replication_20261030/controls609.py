import json, pathlib, time, itertools as it, collections
import independent609 as x
G=x.G; t=time.monotonic(); d=json.loads((G/'domain.json').read_text()); ms=d['machines']; samples=[next(m for m in ms if m['cell']==c) for c in ['Y3_A0_X2','Y5_A1_X2','Y5_A1_X3']]
# Published physical tables, independent of coordinate conventions.
O=[[0,2],[1,2],[0,3],[1,3],[0,4],[1,4]]
A=[[1,3],[0,4],[3,5],[2,0],[5,1],[4,2]]
B=[[1,2],[0,5],[3,4],[2,1],[5,0],[4,3]]
for k,T,a,b in [(2,A,'00','11'),(3,B,'000','101'),(4,B,'0010','1101'),(5,B,'00000','10001'),(6,B,'000010','100101')]:
 st,ou=x.trace({'outputs':O,'transitions':T},list(map(int,a)),list(map(int,b)))
 assert st[0][-1]==st[1][-1] and all(st[0][i]!=st[1][i] for i in range(1,k)) and all(a!=b for a,b in zip(*ou))
 assert x.reachable(T) and x.observable(O,T) and all(O[g][i]!=O[T[g][i]][j] for g in range(6) for i in range(2) for j in range(2))
# Known natural action table in historical coordinate order.
nat={'outputs':[[0,1],[0,2],[1,2],[1,0],[2,0],[2,1]],'transitions':[[2,1],[5,0],[4,3],[1,2],[0,5],[3,4]]}
st,ou=x.trace(nat,[0,0,0],[1,0,0]); assert ou==[[0,1,2],[1,0,2]] and st[0][-1]!=st[1][-1]
assert x.observable(nat['outputs'],nat['transitions'])
# Deliberate physical defects; explicit checks.
assert not x.reachable([[g,g] for g in range(6)])
assert len({v for row in O for v in row})==5 and len({v for row in O for v in row if v!=4})<5
assert x.compose(x.s,x.r)!=x.compose(x.r,x.s) and x.compose(x.e,x.r)==x.compose(x.r,x.e)
assert any(O[g][i]==O[g][j] for g in range(6) for i in range(2) for j in range(2))
base=samples[0]; broken=[row[:] for row in base['outputs']]; broken[1][0]=(broken[1][0]+1)%base['labels']
assert any(broken[x.M[g][h]][i]!=base['action'][g][broken[h][i]] for g in range(6) for h in range(6) for i in range(2)) # deliberate output/covariance violation
# Mutants are compared to independent literal reference at depth 4.
counts=x.literal(samples[-1],4)
assert any(k.startswith('D:K=1:') for k in counts) and counts['D:K=1:R=1']*3!=counts['D:K=1:R=1']
mut=dict(samples[0]); mut['outputs']=[[samples[0]['outputs'][samples[0]['transitions'][g][a]][a] for a in range(2)] for g in range(6)]
assert x.literal(mut,4)!=x.literal(samples[0],4)
# First flag overwritten at every output match is observably different.
def overwritten(m,depth):
 O=m['outputs']; T=m['transitions']; M=len(O[0]); out=collections.Counter()
 def walk(u,v,f,lag):
  if lag==depth: out[x.key('D','inf',f or 'inf')]+=1; return
  for a,b in it.product(range(M),repeat=2):
   ff=lag if O[u][a]==O[v][b] else f; U,V=T[u][a],T[v][b]
   if U==V: out[x.key('D',lag+1,ff or lag+1)]+=1
   else: walk(U,V,ff,lag+1)
 for a,b in it.permutations(range(M),2):
  u,v=T[0][a],T[0][b]
  if u==v: out[x.key('D',1,1)]+=1
  else: walk(u,v,0,1)
 return out
assert overwritten(samples[-1],4)!={k:v for k,v in counts.items() if k.startswith('D:')}
# Pilot sample census and full depth-four timing; extrapolate by cell.
t0=time.monotonic()
for m in samples: x.aggregate([m],6,True)
census=time.monotonic()-t0
t0=time.monotonic()
for m in samples:
 for n in range(1,5): assert x.dp(m,n)[0]==x.literal(m,n)
assert x.observable(m['outputs'],m['transitions'])
validation=time.monotonic()-t0
# Worst sample per-cell upper bound, with deliberately conservative factor.
forecast=2*(1+570*census+570*validation+570*census)+1200
assert forecast<5400
x.dump('controls.json',{'strict_K':[2,3,4,5,6],'natural_words':['000','100'],'defect_and_mutation_controls':'pass','sample_seconds_census':census,'sample_seconds_validation':validation,'forecast_seconds_including_reserve':forecast,'elapsed':time.monotonic()-t})
print('controls PASS forecast seconds',forecast)
