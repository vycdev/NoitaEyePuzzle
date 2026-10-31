print('780_COMPARE775_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
clock('late_775_plan_before');p780=copy.deepcopy(plan780('BX',3));old=load('base775',ROOT/'results/fair_back_text_20261031/base775.py');old.START=START;old.OLD.START=START;p775=old.OLD.plan(2,3,False,'unfenced');fields=['sites','ids','groups','loss','neq','clauses'];same={k:canon(p780[k])==canon(p775[k])for k in fields};assert all(same.values()),same
save('BACK3X_775_EQUIVALENCE.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,passed=True,fields=same,plan775_hash=digest(p775),plan780_hash=digest(p780),tie_bins=F.bins_from_ids(p775['ids']),source_rule_unchanged=True,source_draws=0,new_ciphers=0))
saved=read(D/'SAVED_CENSUS.json');rows0=list(rows(SAVED/'rows.jsonl'));v=[r for r in rows0 if r['id']=='TWIN_ARC20'];gaps=[statistics.mean(r['gap_counts'][i]for r in v)for i in range(11)];save('ADDITIONAL_OWNER_ARITHMETIC.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,BACK3X=dict(claimed_imposed_bin3_4=[63,192],actual_imposed_bin3_4=F.bins_from_ids(p775['ids'])[2:4],same_as_unedited775=True),TWIN_gap2_12=dict(n=len(v),claimed_rounded_means=[30.6,.3,29.5,.7,25.5,.9,22.8,1.2,18.7,1.4,16.4],actual_means=gaps,actual_rounded_means=[round(x,1)for x in gaps]),fixed_rate_projection_retained=sha(D/'PROJECTIONS_FROZEN.json')))
print(canon(dict(passed=True,same=same,tie_bins=F.bins_from_ids(p775['ids']),TWIN_gaps=gaps)),flush=True);checkpoint('late_775_plan',passed=True)
