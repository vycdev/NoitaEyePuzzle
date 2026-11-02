"""Repair a comparison-only int/string histogram key ordering mismatch.

Frozen study876 remains byte-preserved. JSON object keys are strings; normalize
that representation BEFORE sorting to compare dictionaries rather than order.
No generated letter, metric, predicate, draw or serialized study row changes.
"""
import study876 as s
from common876 import *
from recount876 import recount_all
clock('validation_format_repair_before')
trial=873100002
r=next(r for r in lines(G/'reference_rows.jsonl')if r['trial']==trial)
folder=ROOT/'results/gap_miss_redteam_20261102/generated/rebuild'
p=next(p for part in range(2)for p in lines(folder/f'packets{part}.jsonl')if p['trial']==trial)
hist=recount_all(p['ct'])['hist'];canonical_original=canon
assert {str(k):v for k,v in hist.items()}==r['hist']
assert canonical_original(hist)!=canonical_original(r['hist'])
def normalized(x):return canonical_original(json.loads(json.dumps(x,allow_nan=False)))
assert normalized(hist)==normalized(r['hist'])
write(D/'VALIDATION_FORMAT_REPAIR.json',dict(kind='No-value serialization comparison repair',trial=trial,independent_hist={str(k):v for k,v in hist.items()},saved_hist=r['hist'],numeric_dictionaries_identical=True,reason='sort_keys on integer keys sorts numerically; saved JSON keys sort lexically. Normalize JSON key types before canonical comparison.',frozen_study_preserved=True,values_changed=0,fresh_draws_required=False))
s.canon=normalized
s.validate()
