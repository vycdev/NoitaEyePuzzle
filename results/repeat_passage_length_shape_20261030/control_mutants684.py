"""Serialized mutations are fed to the final group consumer."""
from shape684 import *
from copy import deepcopy

def row(t,h,corner=True):return {'id':'K0','trial':t,'language':'en','book':1,'book_language':'en','corner':corner,'hist':h}
base=[row(1,{25:5,28:8,30:5}),row(2,{24:3,28:1}),row(3,{}),row(4,{27:1,29:1},False)]
def consume(rs):return group([x for x in rs if x['corner']])
truth=consume(base);tests={}
# Explicit histogram transformations emulate the affected statistic in actual consumer.
for name,transform in {
 'exclusive_28':lambda h:{(29 if int(k)==28 else k):v for k,v in h.items()},
 'character_weighted':lambda h:{k:v*int(k) for k,v in h.items()},
 'fixed_bin_as_max':lambda h:{28:max(h.values(),default=0)},
 'endpoint_inclusive':lambda h:{int(k)+1:v for k,v in h.items()}
}.items():
 mutant=[dict(r,hist=transform(r['hist'])) for r in base];got=consume(mutant);tests[name]=got!=truth
# tie and varying P must produce exact group-level placements.
assert truth['Q_share']['n']==2 and truth['Q_share']['missing']==1 and truth['Q_share']['equal']==1 and truth['Q_share']['above']==1
assert truth['B_share']['equal']==1 and truth['B_share']['above']==1
assert truth['Q_share']['mid_cdf']==.25
assert all(tests.values());save('ACTUAL_MUTANTS.json',{'status':'PASS','actual_group_consumer_mutants_rejected':tests,'truth':truth,'empty_corner':group([]),'distinct_bug':'Initial controls checked mutant expressions rather than routing all mutants through consumer. Added this harness once and reran all controls and pilot.'})
