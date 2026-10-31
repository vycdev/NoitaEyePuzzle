print('782_FINAL_EXTRAS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *

def counts779():
 clock('validation_779_supplement_before',delivery=True);rr=list(rows(P779/'generated/main/rows.jsonl'));out={}
 for arm in ['R63_SB3L','K0_W1L','K0_F1L']:
  v=[r for r in rr if r['id']==arm];c=[r for r in v if r['CMm5']];out[arm]=dict(n=len(v),M_ge12=event([r['M']>=12 for r in v]),S2_band=event([r['gates']['S2_band']for r in v]),largest_le5=event([r['largest']<=5 for r in v]),CMm5=event([r['CMm5']for r in v]),CM5F=event([r['CM5F']for r in v]),corner_all_scalar={f:describe([r[f]for r in c])for f in ['S2','E8','R','J','M','passages','closures']},corner_raw_bins=[describe([r['bins'][i]for r in c])for i in range(5)],corner_passages18=event([r['passages']>=18 for r in c]),corner_closures69=event([r['closures']>=69 for r in c]),corner_bin4_28=event([r['bins'][3]>=28 for r in c]),corner_bin4_34=event([r['bins'][3]>=34 for r in c]))
 save('779_EXPOSED_COUNT_SUPPLEMENT.json',dict(status='LATE_DESCRIPTIVE',zero_weight=True,cells=out))

def planned_counts(stage):
 state0=state();n=256 if stage=='pilot'else read(D/'MAIN_ALLOCATION.json')['n'];a=read(D/'MAIN_ALLOCATION.json')if stage=='main'else dict(irnull=64,knull=64,rep=0);out={arm:n for arm in PRIMARY if state0['built'].get(arm)=='BUILT'}
 if stage=='pilot':out.update(K0_W1=256,R63_W2=256)
 for arm in PRIMARY[1:]:
  if state0['built'].get(arm)=='BUILT':out[arm+'_NULL']=a['irnull']if arm=='IRREG_SB3L'else a['knull']
 if stage=='main':out.update({arm:a['rep']for arm in REPORT})
 return out

def count_guard():
 clock('validation_planned_counts_before',delivery=True);checks=[]
 for stage in ['pilot','main']:
  expected=planned_counts(stage);actual=dict(collections.Counter(r['id']for r in rows(G/stage/'rows.jsonl')));assert actual==expected,(stage,actual,expected);assert actual==read(G/stage/'TIMING.json')['counts'];checks.append(dict(stage=stage,expected=expected,actual=actual))
 save('PLANNED_COUNTS_VALIDATION.json',dict(passed=True,counts_asserted_independently_against_allocation_before_rebuild=True,checks=checks));checkpoint('validation_planned_counts',passed=True)
