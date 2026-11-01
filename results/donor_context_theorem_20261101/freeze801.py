from common801 import *
from domain801 import COUNTS,THRESHOLDS,plans2,plans3
checkpoint('stage3_freeze_before')
assert read(D/'CONTROLS.json')['pass_all']
save(D/'DOMAIN_FREEZE.json',dict(counts=COUNTS,alphabet='ab',
 two_body=dict(lengths=[4,4],book_length=4,plans=plans2()),
 three_body=dict(lengths=[3,3,3],book_length=3,plans=plans3()),thresholds=THRESHOLDS,
 enumeration='all binary books, all base-body tuples, every menu plan, every threshold; duplicates retained',
 pilot='first book only in each slice; all bases/plans/thresholds',
 budget=dict(factor=2,whole_copies=2,catalogue_stage_seconds=2400,
             native_allowance_seconds=2400,delivery_reserve_seconds=1800),
 counts_before_outcomes=True,no_population_claim=True,
 files=[digest(D/p) for p in ('domain801.py','observer801.py','model801.py','validate801.py','controls801.py')]))
checkpoint('stage3_freeze_after')
