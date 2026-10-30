"""Additional primitive floor, occupancy, exact E and zero interval boundaries."""
import sys
sys.dont_write_bytecode=True
from common740 import *
from controls740 import fixture_row,coherent

def run():
 rows=[];expect=[];i=740000900
 def add(r,c,q=None):
  nonlocal i
  r['trial']=i;i+=1;rows.append(r);expect.append((c,q))
 for f,t in FLOORS.items():
  for x in (t-1,t,t+1):
   r=fixture_row(i,'IRREG_R6_3');r[f]=x;add(r,x>=t)
 for field,value in [('closure_status','UNKNOWN'),('closure_status','AT_LEAST'),('triangle_failures',1),('doubles',1)]:
  r=fixture_row(i,'IRREG_R6_3');r[field]=value;add(r,value=='AT_LEAST')
 for s in (44,45,95,96):
  r=fixture_row(i,'IRREG_R6_3');r['lag'][20]=0;left=s-36
  for j in (20,21,22):r['lag'][j]=min(36,left);left-=r['lag'][j]
  assert left==0;add(r,45<=s<=95)
 for b,vals in [(1,(5,6,7)),(5,(7,8,9))]:
  for x in vals:
   r=fixture_row(i,'IRREG_R6_3');r['lag'][b]=x;add(r,x<=6 if b==1 else x>=8)
 points=[(362,111,False),(363,110,False),(363,111,True),(364,111,True),(363,112,False),(364,112,True)]
 for R,J,q in points:
  r=fixture_row(i,'IRREG_R6_3');r['component_sizes']=[R//J+int(j<R%J) for j in range(J)];add(r,True,q)
 coherent(rows)
 for r,(c,q) in zip(rows,expect):
  z=derive(r);assert z['C5']==c
  if q is not None:assert z['Q']==q and z['E']==(c and q)
 assert abs(cp(0,1024)[1]-(1-.025**(1/1024)))<1e-12
 save('PRIMITIVE_BOUNDARIES.json',{'status':'PASS','rows':rows,'expected_C5_Q':expect,'coherence_audited':len(rows),'zero1024_upper_exact95':cp(0,1024)[1]})
 return len(rows)
if __name__=='__main__':run()
