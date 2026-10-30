"""Non-scoring inventory and historical-control closeout after sequencing stop."""
from sweep520 import *
from collections import defaultdict
clock('closeout_start')
groups=defaultdict(list);violations=0
for c in MENU:
 tables=[]
 for A in (27,30):
  k=key(*c,A);violations+=not valid(k);tables.append(k['actions'])
 groups[sha(canonical(tables))].append(list(c))
old=json.loads((ROOT/'results/rising_hazard_theory_20261030/KEYS.json').read_text())['keys']
maps={}
for A in (27,30):
 a=key(38,1,0,A)['actions'];b=next(x for x in old if x['family']=='COR38' and x['A']==A)['actions'];diff=[(i,j,a[i][j],b[i][j]) for i in range(A) for j in range(83) if a[i][j]!=b[i][j]];maps[str(A)]=dict(differing_entries=len(diff),first=diff[0])
cert=json.loads((ROOT/'results/marathon29_rising_onset_20261030/EXACT_PRIMARY_CERTIFICATE.json').read_text()); row=next(r for r in cert['rows'] if r['id']=='COR30')
assert not row['ratio_pass_exact']
result=dict(nominal=len(MENU),distinct_action_tables=len(groups),alias_excess=len(MENU)-len(groups),alias_groups=[v for v in groups.values() if len(v)>1],legality_violations=violations,COR38_differences=maps,historical_COR30_exact=dict(ratio_pass=row['ratio_pass_exact'],ratio_margin=row['ratio_threshold_margin'],source_sha256=sha((ROOT/'results/marathon29_rising_onset_20261030/EXACT_PRIMARY_CERTIFICATE.json').read_bytes())))
save(D/'INVENTORY.json',result)
save(D/'STATUS.json',dict(status='INCOMPLETE_SEQUENCE_ERROR',reason='Pilot and partial unsaved sweep were started before required full reporting/rebuild consumers and both pilot formulations were complete. The pre-pilot requirement cannot be restored retroactively. Sweep interrupted; no menu result or threshold claims.',nominal=312,scored_pilot=2,full_sweep='NOT_COMPLETE',pass_count='UNKNOWN',unknown_cells=312,physical_text_generated=False))
clock('closeout_checkpoint')
