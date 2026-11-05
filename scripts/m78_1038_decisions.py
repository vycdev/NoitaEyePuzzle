from m78_1038_common import *
clock('stage4_before')
c=read(R/'CENSUS1038.json');assert c['status']=='COMPLETE'
eligible=[s for s in c['candidates']if s['eye_surviving_entries']and not s['LOW_POWER']]
assert not eligible,'A survivor requires the frozen300secondP1 pilot and fresh owner gate; do not close as empty.'
assert all(s['eye_surviving_entries']==0 for s in c['candidates'])
write(R/'STAGE4_1038.json',dict(status='NOT_ADMITTED',reason='No Eye root survives any candidate. No survivor can enter the exposed naming pilot.',eligible_candidates=[],naming_calls=0,exposed_naming_pilot_parents=0,owner_gate='NOT_ADMITTED',fresh_gate_plants=0,fresh_gate_negatives=0,reserved_gate_books_used=[],Eye_naming_calls=0,Eye_parent_null_naming_calls=0,readable_recovered_texts=0,REQUEST_DRAFT_1038='NOT_NEEDED: no survivor or deferred admitted decode exists.',owner_rule='Unchanged98percentcorrect plus all residuals certified by two legal full keys yielding identical complete ciphertext; exact physical re-encryption in>=3of4fresh cases and no readable matchednulls.'))
clock('stage4_complete',status='NOT_ADMITTED',reason='NO_EYE_SURVIVOR')
