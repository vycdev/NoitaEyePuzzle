print('787_FAULT_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables787 import *
from controls787 import fixture,BASE
def run():
 checkpoint('fault_supplement_before');out=[];rs=readrows('pilot');before=digest(rs);counts=expected('pilot');validate(rs,counts,'pilot',read(D/'PLAN_EXPECTATIONS.json'))
 def caught(name,fn):
  try:fn();yes=False
  except(AssertionError,KeyError,ValueError):yes=True
  assert yes,name;out.append(dict(wrong_code=name,rejected=True))
 def late(b,s):return 45<=s<=95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24
 witness=next(r for r in rs if late(r['event_bins'],r['S2'])!=r['LATE5']);bad=copy.deepcopy(rs);r=next(r for r in bad if(r['id'],r['trial'])==(witness['id'],witness['trial']));r['LATE5']=late(r['event_bins'],r['S2']);caught('LATE5 computed from event bins by actual wrong function',lambda:validate(bad,counts,'pilot'))
 fs,fc=fixture('Q4_CANDIDATE');s=copy.deepcopy(BASE);z=primitive(fs);correct=decisions(z,s)
 # A real wrong finalizer substitutes the report-only cell's adverse primitive.
 wrong=copy.deepcopy(z);wrong['Q4_D0']=dict(wrong['Q4'],K0_F1L=1.);assert decisions(wrong,s)==correct
 def wrong_report(z,s):return decisions(dict(z,Q4=z['Q4_D0']),s)
 assert wrong_report(wrong,s)!=correct;out.append(dict(wrong_code='report-only D0 primitive read by label',correct=correct,wrong=wrong_report(wrong,s),rejected=True))
 # A real historical-reference gate would demote an otherwise Candidate.
 def wrong_r63(z,s):
  lab=decisions(z,s)
  if lab['A']=='Q4_CANDIDATE'and z['R63_CMm5']>=.002:lab['A']='Q4_KEEPS'
  return lab
 wrong=copy.deepcopy(z);wrong['R63_CMm5']=1.;assert decisions(wrong,s)==correct and wrong_r63(wrong,s)!=correct;out.append(dict(wrong_code='R63 CMm5 made a gate',correct=correct,wrong=wrong_r63(wrong,s),rejected=True))
 # Overlapping stop conditions test functional priority, not execution order.
 priority=copy.deepcopy(BASE);priority.update(controls_done=False,complete=False,instrument=False,power_A=False,power_B=False)
 assert decisions(z,priority)==dict(A='FAILED_CONTROL',B='FAILED_CONTROL')
 priority['controls_done']=True;assert decisions(z,priority)==dict(A='INCOMPLETE',B='INCOMPLETE')
 priority['complete']=True;assert decisions(z,priority)==dict(A='INSTRUMENT_WEAK',B='INSTRUMENT_WEAK')
 priority['instrument']=True;priority['built']['I_ARC']=False;assert decisions(z,priority)==dict(A='UNPOWERED',B='UNPOWERED')
 out.append(dict(wrong_code='later stop branch preempts earlier active stop',rejected=True))
 # Wrong trial zip constructs a valid-looking cross-trial reference stream;
 # the actual join still rejects its index/book/source metadata.
 bad=copy.deepcopy(rs);refs=[r for r in bad if r['id']=='K0_F1L'and r['language']=='en'];refs[0]['trial'],refs[1]['trial']=refs[1]['trial'],refs[0]['trial'];caught('wrong zip pairs different trials',lambda:paired(bad,'Q4','K0_F1L','CMm5'))
 assert digest(rs)==before;validate(rs,counts,'pilot',read(D/'PLAN_EXPECTATIONS.json'));actual=decisions(primitive(rs),state());render=renderer(primitive(rs),actual);assert json.loads(render)['labels']==finalizer(rs,counts,'pilot',read(D/'PLAN_EXPECTATIONS.json'))
 write(D/'FAULTY_CONSUMERS_SUPPLEMENT.json',dict(status='BOOKKEEPING_SLIP',consumers=out,already_drawn_rows=len(rs),rows_hash_before=before,rows_hash_after=digest(rs),measurements_changed=0,real_finalizer_renderer_identical=True))
 checkpoint('fault_supplement_complete',faults=len(out))
if __name__=='__main__':run()
