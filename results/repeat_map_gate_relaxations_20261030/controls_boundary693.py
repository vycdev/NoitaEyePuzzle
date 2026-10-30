import json
from instrument693 import gate
r={'doubles':0,'triangle_failures':0,'closure_status':'EXACT','passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
h=[0]*64;h[0]=6;h[4]=8;h[8]=31;o=[36]*64
for field,i,threshold in [('passages',3,18),('extras',4,13),('closures',5,69),('noncommuting',6,119),('triangle_agreements',7,25)]:
 for delta in (-1,0,1):
  x=dict(r);x[field]=threshold+delta;assert gate(x,h,o)[1][i]==(delta>=0),(field,delta)
for x in (5,6,7):
 z=h.copy();z[0]=x;assert gate(r,z,o)[1][1]==(x<=6)
for x in (7,8,9):
 z=h.copy();z[4]=x;assert gate(r,z,o)[1][2]==(x>=8)
for x in (44,45,46,94,95,96):
 z=[0]*64;z[8]=x;assert gate(r,z,o)[1][0]==(45<=x<=95)
for indices in (range(4),range(4,8)):
 a=o.copy()
 for j in indices:a[j]=0
 assert not gate(r,h,a)[0]
for status in ('EXACT','AT_LEAST'):
 assert gate(dict(r,closure_status=status),h,o)[0]
assert not gate(dict(r,closure_status='UNKNOWN'),h,o)[0]
assert not gate(dict(r,doubles=1),h,o)[0] and not gate(dict(r,triangle_failures=1),h,o)[0]
print(json.dumps({'status':'PASS','floors':'below/equal/above','S2':'44/45/46/94/95/96','occupancies':'below/tie/above','zero_bins':'each independently','closure_and_safeguards':'PASS'}))
