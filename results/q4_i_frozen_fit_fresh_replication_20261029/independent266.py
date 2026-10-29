"""Supplemental independent aggregate regeneration after seal; no fitting or selection."""
import json,random
from fractions import Fraction as F
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';packets=[json.loads(l) for l in (G/'main_packets.jsonl').open()];knots=json.loads((O/'PROTOCOL.json').read_text())['knots'];published=json.loads((O/'RESULTS.json').read_text())
by={(q['group'],q['c']):q for q in packets};assert len(by)==192
for g in range(8,40):assert all(by[g,c]['key']==by[g,0]['key'] for c in range(6))
rng=random.Random(266000000);weights=[]
for _ in range(2000):
 counts=[0]*32
 for j in range(32):counts[rng.randrange(32)]+=1
 weights.append(counts)
def interval(v):
 vals=sorted(sum(w*x for w,x in zip(weight,v))/32 for weight in weights);return [vals[49],vals[1949]]
def pred(rank):
 left=[(x,F(y)) for x,y in knots if x<=rank];right=[(x,F(y)) for x,y in knots if x>=rank]
 if not left:return F(knots[0][1])
 if not right:return F(knots[-1][1])
 a,u=left[-1];b,v=right[0];return u if a==b else (u*(b-rank)+v*(rank-a))/(b-a)
def exact(v):return f'{v.numerator}/{v.denominator}'
cells=[]
for c in range(6):
 es=[];ranks=[];conf=[0]*6
 for g in range(8,40):
  rank=by[g,c]['score']['rank'];p=pred(rank);es.append(p-F(c,10));ranks.append(rank);conf[sum(p>F(2*j+1,20) for j in range(5))]+=1
 success=[int(abs(e)<=F(7,100)) for e in es]
 cells.append({'c':c/10,'within_07':sum(success),'EN':sum(success[::2]),'FI':sum(success[1::2]),'MAE_exact':exact(sum(map(abs,es))/32),'bias_exact':exact(sum(es)/32),'rank_range':[min(ranks),max(ranks)],'confusion':conf,'conditional_group_bootstrap95':{'success_fraction':interval(success),'MAE':interval([float(abs(e)) for e in es]),'bias':interval([float(e) for e in es])}})
for a,b in zip(cells,published['cells']):
 for k in a:
  if k!='conditional_group_bootstrap95':assert a[k]==b[k],(k,a[k],b[k])
  else:
   for m in a[k]:assert all(abs(x-y)<1e-12 for x,y in zip(a[k][m],b[k][m]))
status='PASS' if all(cells[i]['within_07']>=26 for i in (2,3,4)) else 'MISS';assert status==published['status']
(G/'clean_independent_regeneration.json').write_text(json.dumps({'status':status,'groups':32,'packets':192,'cells':cells,'method':'independently rebuilt from physical packet ranks using rational interpolation and group multinomial bootstrap weights'},indent=2)+'\n')
(O/'SUPPLEMENTAL_AUDIT.json').write_text(json.dumps({'status':'PASS','all_six_cells_regenerated':True,'key_pairing_groups':32,'added_after_seal':'Supplemental independent output regeneration only; frozen estimator, selection and original validation unmodified.'},indent=2)+'\n')
