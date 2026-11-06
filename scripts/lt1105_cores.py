"""Deletion-minimal unary fact cores with a schedule after each deletion."""
from lt1105_legality import *
from lt1105_independent import schedule_domains,exact_fact_check,scalar_fact_domain

def derive_core(m,ct,sufficient,cap=120):
 start=time.monotonic();core=[tuple(x) for x in sufficient];calls=[];removals=[];unresolved=False
 for c in list(core):
  if time.monotonic()-start>=cap:unresolved=True;break
  sub=[v for v in core if v!=c];o=invert(m,ct,cap=min(10,max(.01,cap-(time.monotonic()-start))),facts=sub)
  calls.append(dict(removed=list(c),status=o['status'],seconds=o['seconds']))
  if o['status']=='DEAD':core=sub
  elif o['status']=='UNRESOLVED':unresolved=True
 if unresolved:return dict(status='UNRESOLVED_CORE_MINIMALITY',core=list(map(list,core)),calls=calls)
 for c in core:
  sub=[v for v in core if v!=c];o=invert(m,ct,cap=10,facts=sub)
  if o['status']!='OPEN':return dict(status='UNRESOLVED_DELETION_WITNESS',core=list(map(list,core)),calls=calls)
  d=schedule_domains(m,ct,o['schedule'],sub);assert all(d.values());removals.append(dict(removed=list(c),schedule=o['schedule'],domains={str(y):sorted(v) for y,v in d.items()}))
 ind=exact_fact_check(m,ct,core,cap=30)
 if ind['status']=='OPEN':raise AssertionError('TICK_CONTROL_FAIL: independent core SAT contradicts CP UNSAT')
 if ind['status']!='DEAD':return dict(status='UNRESOLVED_INDEPENDENT_CORE',core=list(map(list,core)),independent=ind,calls=calls)
 return dict(status='CERTIFIED',core=[dict(body=b,offset=t,glyph=ct[b][t]) for b,t in core],size=len(core),deletion_minimal=True,removal_witnesses=removals,independent=ind,calls=calls,explanation='The equations q(b,t)=t+sum(previous hidden bits), bit=1 iff emitted offset is a bank site with rank in R, and a single shared physical preimage per displayed glyph have no joint solution. Every omitted observation is unconstrained. Each single deletion has the saved scalar-checked tick schedule. This is a unary impossibility proof, independent of letters, language or glyph injection.')

def single_glyph_core(m,ct,coords):
 c=minimal_fact_core(m,coords);pairs=list(map(tuple,c['coordinates']));y=ct[pairs[0][0]][pairs[0][1]];assert all(ct[b][t]==y for b,t in pairs)
 ind=scalar_fact_domain(m,pairs);assert not ind
 for w in c['removal_witnesses']:
  sub=[v for v in pairs if list(v)!=w['removed']];schedule=[[] for _ in ct]
  for row in w['schedules']:schedule[row['body']]=row['bits']
  d=schedule_domains(m,ct,schedule,sub);assert all(d.values()) and all(w['site'] in v for v in d.values())
 return dict(status='CERTIFIED',core=[dict(body=b,offset=t,glyph=y) for b,t in pairs],size=len(pairs),deletion_minimal=True,removal_witnesses=c['removal_witnesses'],independent=dict(status='DEAD',implementation='literal scalar source-rank/clock state-set DP',site_count=0),explanation=c['reason'])

def verify_open(m,ct,o):
 d=schedule_domains(m,ct,o['schedule']);assert all(d.values()) and {str(y):sorted(v) for y,v in d.items()}==o['domains'];return True

def main():
 clock('core_controls_before');rows=[]
 for i in range(4):
  m=member((0,13),(0,));pt=[[random.Random(1105010800+i+b).randrange(27) for _ in range(8)] for b in range(2)];sig=list(range(83));ct=encode(m,pt,sig);ct[1][1]=ct[0][0];o=invert(m,ct,cap=10,core=True);assert o['status']=='DEAD';c=derive_core(m,ct,o['sufficient_core']);assert c['status']=='CERTIFIED' and c['size']==2;rows.append(dict(i=i,core=c))
 write(R/'CORE_CONTROLS1105.json',dict(status='PASS',cases=rows));clock('core_controls_complete',cases=4)
if __name__=='__main__':main()
