"""Resume the frozen width ladder after terminal-monitor accounting correction."""
from wd1259_campaign import *

def main():
 clock('resume_width_ladder');ensure_freeze();ladder=read(R/'LADDER1259.json');assert len(ladder['rows'])==1 and ladder['rows'][0]['support']==4 and ladder['rows'][0]['passed'];done=ladder['rows'];highest=4
 f=R/'FINAL1259.json'
 if f.exists():(R/'FINAL_INITIAL1259.json').write_bytes(f.read_bytes())
 dump('CONTINUATION1259',dict(utc=utc(),script=pin(Path(__file__)),reason='Continue at next planned width after restoring a timely exact certificate; same converter, samples, seeds,600s budget and success rule.',solver_code=read(R/'FREEZE1259.json')['code']));checkpoint('Resume frozen width ladder at s8 after accounting correction')
 def rung(s):
  nonlocal highest
  clock('width_'+str(s));name='width'+str(s);cases=make_cases(name,s,1259000100000+s*100,controls=True);rows=run_cases(name,cases);g=grade(name,cases,rows);passed=g['certified']==2 and g['aggregate']['plant']['moved_top1_accuracy']>=.90 and g['aggregate']['shuffle']['moved_top1_accuracy']<=.10;done.append(dict(support=s,passed=passed,certified=g['certified'],plants=2,plant_moved_top1=g['aggregate']['plant']['moved_top1_accuracy'],shuffle_moved_top1=g['aggregate']['shuffle']['moved_top1_accuracy'],counting=bits(s)))
  if passed:highest=s
  else:anatomy(name,g)
  dump('LADDER1259',dict(utc=utc(),rows=done,highest_passing=highest));clock('width_'+str(s)+'_complete');checkpoint('Width '+str(s)+' sealed plants and shuffle controls graded');return passed
 if rung(8):
  if rung(16):
   if rung(24):rung(32)
  else:rung(12)
 cohort=None
 if highest>=8:
  clock('stage3_cohort');name='cohort'+str(highest);cases=make_cases(name,highest,1259000200000+highest*100,count=4,nulls=True);rows=run_cases(name,cases);g=grade(name,cases,rows);cohort=dict(support=highest,certified=g['certified'],plants=4,nulls=2,null_legal=g['null_legal']);dump('COHORT1259',cohort);checkpoint('Largest passing width fresh sealed cohort graded')
 dump('FINAL1259',dict(utc=utc(),done=done,largest_passing=highest,cohort=cohort,stop='FIRST_FAILURE_AFTER_DECLARED_BISECTION_OR_LADDER_END',elapsed=clock('campaign_complete'),readable_eye=False))
if __name__=='__main__':main()
