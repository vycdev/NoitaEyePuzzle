"""Correct a stale driver checkpoint explanation without changing any result."""
from common878 import *

clock('law_gate_receipt_correction_before')
power=read(D/'POWER.json')
assert power['qualified_settings']==[] and not power['reachable']
assert all(v['rate']>=.1 for v in power['reachability'].values())
old=next(json.loads(line)for line in(D/'CLOCK.jsonl').read_text().splitlines()if json.loads(line)['stage']=='law_main_not_run')
correct='CANNOT_REACH at selection prerequisite: no setting has selection-half MAPW>=5%; fallback pilots are unqualified diagnostics. Both diagnostics pass the numerical S2 reach threshold.'
write(D/'LAW_GATE_CORRECTION.json',dict(original_checkpoint=old,correct_reason=correct,diagnostic_S2_rates=power['reachability'],scientific_values_changed=False,fresh_draws_required=False,cause='The running driver function retained its earlier explanation string after the on-disk text was corrected; qualification consumer and all computed values already used the correct selection guard.'))
repairs=read(D/'REPAIRS.json')
repairs['repairs'].append(dict(issue='Stale law-main-not-run checkpoint explanation',action='Preserve original clock line; add LAW_GATE_CORRECTION.json and a correction checkpoint. No event, classification, selection, count or p value changes.',value_change=False))
write(D/'REPAIRS.json',repairs)
checkpoint('law_gate_receipt_corrected',correct_reason=correct)
