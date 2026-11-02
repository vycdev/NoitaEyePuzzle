"""Independent finite null witness verifier; no producer imports or map library."""
from common885 import *
clock('independent_shift_witness_before')
w=read(D/'SHIFT_WITNESSES.json')['witnesses'][0];s=read(G/(w['setting']+'_SHIFT_WITNESS_SOURCE.json'));pt=s['pt'];body=w['body'];width=s['spec']['W'];opening=OPEN[body]
# Separate direct substring scan, with maximality verified at both ends.
windows=[]
for a in range(8):
 for b in range(a+1,9):
  for shift in range(-len(pt[a])+1,len(pt[b])):
   if shift==0:continue
   left=max(0,-shift);right=min(len(pt[a]),len(pt[b])-shift);at=left
   while at<right:
    if pt[a][at]!=pt[b][at+shift]:at+=1;continue
    start=at
    while at<right and pt[a][at]==pt[b][at+shift]:at+=1
    if at-start>=24:windows.append((a,b,shift,start,at))
protected=[set(range(OPEN[b]+1))for b in range(9)]
for p in s['placements']:protected[p['body']].update(range(p['start'],p['start']+len(p['text'])))
equations=[]
for a,b,d,start,stop in windows:
 for p in range(start,stop):
  q=p+d
  if a==body and p not in protected[a]and q in protected[b]:equations.append(dict(clock=p,partner_body=b,partner_clock=q,required=pt[b][q],window=[a,b,d,start,stop]))
  if b==body and q not in protected[b]and p in protected[a]:equations.append(dict(clock=q,partner_body=a,partner_clock=p,required=pt[a][p],window=[a,b,d,start,stop]))
assert equations
results=[]
for kind in ['cyclic','physical']:
 shifts=range(1,width)if kind=='cyclic'else [d for d in range(-opening-1,len(pt[body])-opening-width)if d]
 for delta in shifts:
  candidate=s['frame_pt'][body][:];letters=s['strips'][body][:];begin=opening+1
  if kind=='cyclic':letters=[letters[(j+delta)%width]for j in range(width)]
  else:begin+=delta
  for j,c in enumerate(letters):
   if begin+j not in protected[body]:candidate[begin+j]=c
  bad=[e for e in equations if candidate[e['clock']]!=e['required']]
  assert bad,(kind,delta,'counterexample to claimed obstruction')
  results.append(dict(kind=kind,delta=delta,failed_equation=bad[0],got=candidate[bad[0]['clock']]))
assert all(pt[body][e['clock']]==e['required']for e in equations)
assert set((r['kind'],r['delta'])for r in w['alternatives'])<=set((r['kind'],r['delta'])for r in results)
write(D/'SHIFT_WITNESS_INDEPENDENT.json',dict(passed=True,setting=w['setting'],index=w['index'],body=body,zero_shift_passes=True,alternatives=len(results),equations=equations,results=results,scope='Every nonzero cyclic letter shift and every positive or negative rigid shift keeping the complete latent W strip inside the body, including shifts under a protected opening. All opening/object positions stay fixed. This broadens the original91-alternative certificate by21 backward shifts.',no_recovery_solver=True))
checkpoint('independent_shift_witness_complete',alternatives=len(results),equations=len(equations))
