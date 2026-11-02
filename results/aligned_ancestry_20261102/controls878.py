from common878 import *
import copy
import sites878 as Sites,ancestry878 as AS,decision878 as DEC
from pipeline878 import Bridge,key,packet,null_packet,recount_packet
from counter878 import decorate
import census878 as CS

def addjoint(p):
 r=p['row'];g=r['gap_counts'];r['JOINT51']=bool(2<=g[0]<=8 and 3<=g[1]<=15 and 18<=g[2]<=34 and 45<=r['S2']<=95 and r['LATE5']);return p

def audit(p):
 r=p['row'];assert r['closures_exact']and r['closures_m_exact'],'CAPPED_CLOSURES'
 assert r['LATE5']==(45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and r['bins'][2]<=24 and r['bins'][3]>=28 and r['bins'][4]<=24),'LATE5_VALUE'
 return True

def reach(rows):return any(sum(r['S2']>=45 for r in rows if r['cell']==c)/sum(r['cell']==c for r in rows)>=.1 for c in {r['cell']for r in rows})
def validate_reach(rows,claimed):assert reach(rows)==claimed,'FALSE_REACH'

def run():
 clock('controls_before');start=time.monotonic();out=[];b=Bridge('controls')
 try:
  plan=Sites.build('RUN_M',878200000);Sites.validate(plan)
  s=AS.generate(AS.SETTINGS[0],878200000,0);AS.validate(s)
  a=Sites.generate('REAL',878200000,0);p=addjoint(packet(s,key(b,878200000,s['A'],'I_ARC'),'C1','I_ARC',878200000,0,'control'));audit(p);recount_packet(p)
  # K0P and null use the actual physical path before the main.
  kp=addjoint(packet(s,key(b,878200000,s['A'],'K0P'),'C1','K0P',878200000,0,'control'));audit(kp);recount_packet(kp)
  for pp in [p,kp]:nn=addjoint(null_packet(pp,878200000));audit(nn);recount_packet(nn)
  def fault(name,fn):
   reason=None
   try:fn()
   except(AssertionError,ValueError)as e:reason=str(e)
   label=DEC.verdict([p['row']],dict(faults=[reason]if reason else[],complete=True,powered=True,reachable=True),{})
   assert reason and label=='FAILED_CONTROL',(name,reason,label);out.append(dict(name=name,reason=reason,label=label))
  q=copy.deepcopy(plan);q['anatomy']['forced_bins'][0]+=100;fault('off-dose falsely reported',lambda:Sites.validate(q))
  q=copy.deepcopy(plan);q['anatomy']['read_ciphertext']=True;fault('thinning reads ciphertext',lambda:Sites.validate(q))
  q=copy.deepcopy(plan);move=next(m for m in q['anatomy']['moves']if len(m['sites'])>1);move['sites'].pop();fault('run split by move',lambda:Sites.validate(q))
  q=copy.deepcopy(s);q['generator_inputs'].append('return lag table');q['pt'][0][-1]=(q['pt'][0][-1]+Sites.REAL['anatomy']['forced_bins'][0])%q['A'];fault('functional lag or site leak',lambda:AS.validate(q))
  q=copy.deepcopy(s);q['ancestry_edits'][0]['words'][0]['after']+='a';fault('replacement shifts clock',lambda:AS.validate(q))
  nn=AS.structural_null(s,878200000);AS.validate_null(s,nn)
  q=copy.deepcopy(nn);q['pt']=copy.deepcopy(s['pt']);fault('null retains alignment',lambda:AS.validate_null(s,q))
  q=copy.deepcopy(p);q['row']['closures']=min(69,q['row']['closures']);q['row']['closures_exact']=False;fault('capped closure counter',lambda:audit(q))
  rr=decorate(CS.measure(s['pt']),s['pt']);rr.update(half='confirmation',setting=s['setting'],law='C1');fault('confirmation selection',lambda:DEC.select([rr],'C1'))
  q=copy.deepcopy(p['row']);q['S2']=26;fault('false reach below S2 band',lambda:validate_reach([q],True))
  # The site native observer must agree with a separate Python closure.
  checks=0
  for cell in Sites.CELLS:
   pp=Sites.build(cell,878200001);u=UF()
   for x,y in Sites.BASE:u.union(x,y)
   for i,j,t in pp['sites']:u.union(OFF[i]+t,OFF[j]+t)
   assert Sites.counts(Sites.forced(u))==pp['anatomy']['forced_bins'];checks+=1
  write(D/'CONTROLS.json',dict(status='PASS',faults=out,clean_physical_packets=4,independent_plan_closures=checks,seconds=time.monotonic()-start))
  checkpoint('controls_complete',seconds=time.monotonic()-start,faults=len(out))
 finally:b.close()
if __name__=='__main__':run()
