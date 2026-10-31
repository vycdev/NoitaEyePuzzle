print('780_SUPPLEMENT_CONTROLS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from controls780 import *
clock('late_control_supplement_before');template=next(rows(G/'precontrol/rows.jsonl'));row=fixture_row(template,780049000,'TWS_SB3L',True,[4,11,17,34,17]);out=[];folder=G/'extra_mutants';folder.mkdir(exist_ok=True)
for mutant in ['FORWARD','LAG1_3','FAR']:
 with text_context('SB3L',3):
  anchors=[x for x in(BASE83 if mutant=='FAR'else L32)if x[2]-S.FORK[x[:2]]>=4 or mutant=='LAG1_3'];wanted=sorted({(i,j,x)for i,j,t in anchors for x in(range(t,min(t+4,min(L[i],L[j])))if mutant=='FORWARD'else range(max(S.FORK[i,j]+1,t-3),t+1))});order=anchors+[x for x in wanted if x not in anchors];selected=[];loss=[]
  for h in order:
   why=S.feasible(S.closure(selected+[h]))
   if why:loss.append(dict(site=h,reason=why))
   else:selected.append(h)
  p=F.finish(3,wanted,selected,loss,[])
 wrong=copy.deepcopy(row);wrong['plan_hash']=digest(p);assert wrong['plan_hash']!=row['plan_hash'];save(mutant+'.json',wrong,folder)
 try:rowcheck(read(folder/(mutant+'.json')),'fixture')
 except AssertionError as e:out.append(dict(mutant=mutant,rejected=True,actual_wrong_plan_hash=digest(p),actual_sites=len(p['sites']),serialized_adapter=True,reason=str(e)))
 else:raise AssertionError(mutant)
old=read(G/'late_descriptive_retired/OWNER_COUNTS_RECOUNT_before_attribution_correction.json');save('LATE_DESCRIPTIVE_CORRECTIONS.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,owner_attribution=dict(description='Removed an extra TWIN:K0 LATE4 comparison that the helper mistakenly attributed to the lead. The supplied1273:184 is the MF comparison againstR63, which is confirmed. Its measured extra comparison1259:46 and all scientific measurements were unchanged; original helper output retained.',old_hash=digest(old),retained='generated/late_descriptive_retired/OWNER_COUNTS_RECOUNT_before_attribution_correction.json'),saved_balance=dict(description='Initial stage1first256 stream entries are not exactly balanced after source drops; independent128EN128FI supplement reproduces45986 denominator and leaves frozen projection untouched.',receipt='SAVED_BALANCED_RECOUNT.json'),additional_serialized_mutants=out,descriptive_status=dict(counter_fork_masks='LATE_DESCRIPTIVE: prototype reducer fixtures exercised default false; actual zero-weight mask outputs are audited after the main cohort, never used for selection.'),scientific_values_changed=0,verdict_rules_changed=0))
checkpoint('late_control_supplement',passed=True,zero_weight=True)
