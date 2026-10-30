import metrics474 as M
from inherited474 import *
B=M.B

def audit(ss,z,arms):
 cells=z['cells'];matched=[a for a in arms if a!='NAT' and a!='PLANT_FULL']
 for a,c in cells.items():
  rows=[x for x in ss if x['id']==a]
  assert c['joint']==sum(x['joint'] is True for x in rows)
  assert c['corner']==sum(x['E8'] is not None and x['E8']<=.227 and 55<=x['S2']<=80 and x['joint'] is True for x in rows)
  for j in range(64):
   assert c['first_return']['events'][j]==sum(x['first_returns']['events'][j] for x in rows)
   assert c['first_return']['risk'][j]==sum(x['first_returns']['risk'][j] for x in rows)
 if z['context']['phase']!='main':return
 best=sorted(matched,key=lambda a:(-cells[a]['corner'],cells[a]['E8']['median'] if cells[a]['E8']['median'] is not None else float('inf'),abs(cells[a]['S2']['median']-67),matched.index(a)))[0];assert best==z['best']
 if any(c['doubles'] or c['conflicts'] for c in cells.values()):v='FAILED_CONTROL'
 elif cells[best]['corner']>0 and cells[best+'_NULL']['corner']>=cells[best]['corner']:v='NULL_REACHES'
 elif all(cells[a]['E8']['bootstrap95'][0] is not None and cells[a]['E8']['bootstrap95'][0]>.227 for a in matched):v='NO_TWO_LEVER_ESCAPE'
 elif any(cells[a]['E8']['median'] is not None and cells[a]['E8']['median']<=.227 and 55<=cells[a]['S2']['median']<=80 and cells[a]['joint']>=10 for a in matched):v='TWO_LEVER_ESCAPE'
 else:v='TWO_LEVER_PARTIAL'
 assert z['verdict']==v

def hazard_independent(S):
 events=[0]*64; risk=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   if not 0<d<min(len(a),len(b)):continue
   lim=min(64,min(len(a),len(b))-d-1)
   for k in range(1,lim+1):
    risk[k-1]+=1
    if a[d+k]==b[d+k]:events[k-1]+=1;break
 return {'events':events,'risk':risk}

def physical(qs,ss):
 for q,s in zip(qs,ss):assert hazard_independent(q['S'])==s['first_returns']
