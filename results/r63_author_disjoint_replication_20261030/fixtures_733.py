"""Coherent primitive-level fixture factory for consumer rehearsal."""
import measure_733 as M

def row(j,arm,on):
 h=[2,2,1,1,2,2,2,2,31 if on else 30]+[0]*55;o=[36]*64
 g=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=0)
 jj,cc=M.flags(g,h,o,0)
 return dict(trial=j['trial'],id=arm,book=j['book'],language=j['language'],source_hash=f"source:{j['trial']}",deck_hash=f"deck:{j['trial']}",core_hash=f"core:{j['trial']}",key_hash=f"key:{j['trial']}:{arm}",J5=jj,C5=cc,S2=sum(h[:32]),E8=sum(h[:8])/sum(h[:32]),lag_hits=h,lag_opportunities=o,doubles=0,**g)

def pairs(plan,assignment):
 rows=[]
 for i,j in enumerate(plan):
  state=assignment(j,i)
  for arm,value in zip(('R_6_3','K0'),state):rows.append(row(j,arm,value))
 return rows
