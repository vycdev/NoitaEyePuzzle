"""Predeclared lower-bracket bisection; the scientific solver is unchanged."""
from wd1259_campaign import *

def declare():
 clock('declare_lower_bisection',True);dump('BISECTION_FREEZE1259',dict(utc=utc(),before_s6_s7_plants=True,before_width8_seal=not(R/'SEAL_width8.json').exists(),task_basis='Task title asks for move-support ladder then bisection. Original explicit ladder froze only the8–16 midpoint12 and omitted the4–8 bracket. This amendment completes that requested axis, without altering any numerical method or pass rule.',plan='Only if width8 fails after width4 passes: fresh s6 two plants/two shuffles. Stop if6fails. If6passes, fresh s7 two plants/two shuffles, then stop at the known8failure or first new failure. No cohort when largestpassing<8.',seeds='Same frozen1259000100000+s*100+i plants,1259000300000+s*100+i whole-text shuffles; no samples generated at declaration.',call_seconds=600,solver_freeze=pin(R/'FREEZE1259.json'),code=pin(Path(__file__)),no_solver_tuning=True))
 checkpoint('Predeclare requested lower width-bracket bisection before new plants')
def main():
 clock('stage2_lower_bisection');ensure_freeze();f=read(R/'BISECTION_FREEZE1259.json');assert f['code']==pin(Path(__file__));ladder=read(R/'LADDER1259.json');assert [(x['support'],x['passed'])for x in ladder['rows']]==[(4,True),(8,False)];done=ladder['rows'];highest=4
 (R/'FINAL_BEFORE_BISECTION1259.json').write_bytes((R/'FINAL1259.json').read_bytes())
 for s in (6,7):
  clock('width_'+str(s));name='width'+str(s);cases=make_cases(name,s,1259000100000+s*100,controls=True);rows=run_cases(name,cases);g=grade(name,cases,rows);passed=g['certified']==2 and g['aggregate']['plant']['moved_top1_accuracy']>=.90 and g['aggregate']['shuffle']['moved_top1_accuracy']<=.10;done.append(dict(support=s,passed=passed,certified=g['certified'],plants=2,plant_moved_top1=g['aggregate']['plant']['moved_top1_accuracy'],shuffle_moved_top1=g['aggregate']['shuffle']['moved_top1_accuracy'],counting=bits(s)))
  if passed:highest=s
  else:anatomy(name,g)
  dump('LADDER1259',dict(utc=utc(),rows=done,highest_passing=highest));clock('width_'+str(s)+'_complete');checkpoint('Bisection width '+str(s)+' sealed plants and controls graded')
  if not passed:break
 dump('FINAL1259',dict(utc=utc(),done=done,largest_passing=highest,cohort=None,stop='LOWER_BRACKET_BISECTION_COMPLETED_NO_WIDTH8_PASS',elapsed=clock('bisection_complete'),readable_eye=False))
if __name__=='__main__':declare()if len(sys.argv)>1 and sys.argv[1]=='declare'else main()
