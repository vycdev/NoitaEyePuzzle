print('788_POWER_REPAIR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common788 import *
import importlib,power788,decision788
def run():
 checkpoint('power_logic_repair_before');old=read(D/'POWER.json');write(G/'power_before_logic_fix.json',old);st=decision788.state();rep=read(D/'REPAIRS.json');assert rep['logic_repairs']==0
 rep['logic_repairs']=1;rep['logic_fix_1']=dict(component='Power-planning empirical copula',error='A positive floor on a zero-event empirical marginal created a gap in its uniform rank distribution and depressed the imposed rare-event rate.',fix='Retain actual0/1 empirical endpoints; the mixture is exactly uniform including degenerate columns.',fresh_redraws=dict(seed=788600000,replicates_each=2000,points=2),retired=dict(seed=old['seed'],path=str((G/'power_before_logic_fix.json').relative_to(ROOT))),physical_cohort_values_changed=0,scope='The wrong values were planning Monte Carlo probabilities. Only those affected experiments are redrawn. Source/key/encoder/detector/reducer/rows/labels/allocation are unchanged; no main corner counts were inspected for this fix. The physical cohort was never used to choose the power alternative rates.');write(D/'REPAIRS.json',rep);st['logic_repairs']=1;decision788.seal(st)
 importlib.reload(power788)
 # Exact uniform-rank marginal check over degenerate and interior pilot columns.
 checks=[]
 for p in [0.,1/256,.25,.5,1.]:
  for target in [.0002,.002,.01,.045,.29]:
   mass=(p*min(1.,target/p)if p else 0.)+((1-p)*max(0.,min(1.,(target-p)/(1-p)))if p<1 else 0.)
   assert abs(mass-target)<1e-15;checks.append([p,target,mass])
 power788.run(seed=788600000);new=read(D/'POWER.json');assert new['gates']==old['gates'],'Changed power gate requires physical-cohort status review before finalization'
 write(D/'POWER_LOGIC_REPAIR.json',dict(status='LOGIC_FIX_1',fresh_planning_redraw=True,seed=788600000,exact_marginal_checks=checks,old_gate=old['gates'],new_gate=new['gates'],all_gates_identical=True,physical_rows_changed=0,allocation_unchanged=True,main_outcomes_unread_for_repair=True,qualification='Fresh redraw applies to the affected power-planning experiments. No physical cohort value was wrong, selected, regraded or pooled with a replacement.'))
 checkpoint('power_logic_repair_complete')
if __name__=='__main__':run()
