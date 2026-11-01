print('798_STAGE0_SEAL_ENTRY',flush=True)
from base798 import *
from production798 import finalizer
from main798 import proposals_from_history
clock('stage0_seal_before')
old=ROOT/'results/joint_source_filter_20261101'
assert read(G/'pilot_proposals.json')==read(old/'generated/pilot_proposals.json')
assert read(G/'pilot_jobs.json')==read(old/'generated/pilot_jobs.json')
assert list(rows(G/'pilot_sources.jsonl'))==list(rows(old/'generated/pilot_sources.jsonl'))
assert read(D/'control_empty_validation.json')['faulty_consumers_rejected']==79
cases=[({'pass':True},{'missing':0},{'ok':1},'ATTRIBUTION_COMPLETE'),({'pass':True,'slow':True},{'missing':0},{'ok':1},'PILOT_TOO_SLOW'),({'pass':True,'slow':True,'weak':True},{'missing':0},{'ok':1},'INSTRUMENT_WEAK'),({'pass':True,'weak':True},{'missing':1},{'ok':1},'INPUT_LIMITED/INCOMPLETE'),({'pass':True,'late':True},{'missing':1},{},'CONTROL_ORDER_MISSED'),({'pass':False,'late':True},{'missing':1},{},'FAILED_CONTROL')]
for c,s,d,w in cases:assert finalizer(json.loads(canon(c)),json.loads(canon(s)),json.loads(canon(d)))['label']==w
# Exhaustive original trial ledger reconstruction is planning only, before any
# production source is regenerated or observed.
ps,sv,original=proposals_from_history();assert len(ps)==9652
save('STAGE0.json',dict(pass_control=True,historical_source_objects=15,selected_suffixes=10,exact796_objects_match=True,rendered_tables=24,faulty_consumers=79,labels=[c[3] for c in cases],proposal_identity_plan_count=len(ps),clock=clock('stage0_seal_after')))
