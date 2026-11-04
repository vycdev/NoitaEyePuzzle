"""Close only stages whose explicit survivor gate was not met."""
from cr1036_common import *
clock('stage4_decision_before');c=read(R/'CENSUS1036.json');assert c['status']=='COMPLETE'
eligible=[r for r in c['rules']if r['eye_surviving_entries']and not r['LOW_POWER']]
assert not eligible,'Stage4 naming pilot required for eligible survivors; no-survivor closeout cannot bypass it.'
write(R/'NAMING_PILOT1036.json',dict(status='NOT_ADMITTED',reason='No nonLOW_POWER Eye root survives the complete frozen census.',calls=0,plants_generated=0,gate_credit=0))
clock('stage4_complete',status='NOT_ADMITTED')
clock('stage5_decision_before')
write(R/'GATE1036.json',dict(status='NOT_ADMITTED',reason='No Stage4 naming pilot is admitted or passes. Owner>=98percent plus certified ciphertext-equivalent residuals and exact all-body re-encryption remains unchanged.',positive_plants_generated=0,negatives_generated=0,calls=0,used_ids=[],reserved_gate_books_used=[]))
write(R/'EYE_RUN1036.json',dict(status='UNRUN',reason='No survivor naming pilot or fresh owner gate passes.',Eye_naming_calls=0,Eye_parent_null_naming_calls=0,readable_texts=0,counts_only_census_distinct=True))
clock('stage5_complete',status='UNRUN')
