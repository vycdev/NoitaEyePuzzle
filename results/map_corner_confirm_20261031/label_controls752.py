from core752 import *
from site752 import midp
from place752 import placement_label
# Reachable site labels follow the exact ordered expression used by production.
def site_label(power_label,bin_p,shift_p):return 'STAT_WEAK' if power_label=='STAT_WEAK' else 'SITES_SPECIAL' if bin_p<.01 and shift_p<.01 else 'SITES_ORDINARY'
assert site_label('STAT_WEAK',0,0)=='STAT_WEAK'
assert site_label('STAT_POWER_OK',.001,.002)=='SITES_SPECIAL'
assert site_label('STAT_POWER_OK',.01,0)=='SITES_ORDINARY'
assert midp([1,2,2,3],2)['p']==1
assert midp([1,2,2,3],4)['p']==0
save('SITE_LABEL_REHEARSAL.json',dict(status='PASS',labels=['STAT_WEAK','SITES_SPECIAL','SITES_ORDINARY'],midp_tie='knownanswer central1 extreme0, MonteCarlo resolution printed',before_any_Eye_comparison=True))
for n in ('1793407215.8800159','1793407215.8800159.TIMING.json'):
 p=ROOT/n
 if p.exists():p.rename(G/('preblock_misdirected_'+n))
r=load(P/'REPAIRS.json');r['preblock_no_value'] += ['Stage0 saved-worker call omitted its output-path argument; corrected and own numericfilename outputs moved to task generated storage. All8 saved objects and64 row gates rerun before newstudy values.', 'Large serialized finalizer fixtures copied unusedsite metadata; own slow rehearsal interrupted and compact full measurement rows used. Allten labels and actual validator rerun.', 'Before site comparisons, no33-64 scope clarified to remove original17 sites before relocation, keeping null/observed counts equal; freezehash renewed.', 'One patch-tool request stalled without edits or output; cancelled its own toolcell and continued via direct task-owned source file. No measurement changed.']
save('REPAIRS.json',r);seal()
x=load(P/'CONTROL_LEDGER.json');x['items']['site_freeze_BIN_SHIFT_scope_and_labels']['receipt']='SITE_LABEL_REHEARSAL.json';save('CONTROL_LEDGER.json',x);seal();save('CONTROL_CHECKLIST.json',dict(status='DONE',items=x['items'],before_first_stage1_Eye_value=True))
print('PASS',flush=True)
