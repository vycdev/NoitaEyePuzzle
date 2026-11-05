from rd1039_common import *
clock('stage3_admission_before')
p=read(R/'PILOT1039.json')
assert p['status']=='FAIL_REQUIRED_NARROW_DEATH' and p['LOW_POWER']
write(R/'CENSUS1039.json',dict(status='NOT_ADMITTED_PILOT_LOW_POWER',
      eye_entries_called=0,eye_parent_null_entries_called=0,eye_surviving_entries=None,null_surviving_entries=None,
      one_sided_exact_p=None,SIGNAL=False,nonzero_only_survivors=None,first_contradiction_histogram=None,
      reason='Frozen pilot required4nonzero narrow deaths and got0;10/32synthetic nulls survive, exceeding25percent. The explicit stop rule forbids Stage3Eye contact. There is no newEye/null survival estimate or pvalue.',
      protocol_pushed=False,eye_payload_read_or_hashed=False,naming_calls=0,
      equivalent_model='DOMAIN1039proves all common initial bank/reserve starts equivalent to the narrow729root model. No additional legal opening or deeper contradiction can be created by this common initial rotation under a fixed propagation order.',
      not_a_family_exclusion=True))
for name,why in [('P1_PILOT1039','No Eye census admitted and no survivors selected.'),
                 ('GATE1039','Stage2pilot failed; all4reserved English books stay unplanted.'),
                 ('EYE_RUN1039','Neither a survivor nor a fresh owner gate is available;0Eye naming calls.'),
                 ('FALLBACK1039','The explicit Stage2LOW_POWER stop precedes the conditional Stage4fallback. No newF3/F1Eye census is admitted. The same initial-state gauge applies to blank fields and their equality constraints.')]:
    write(R/(name+'.json'),dict(status='NOT_ADMITTED',reason=why,positive_calls=0,negative_calls=0,eye_calls=0,
          gate_credit=0,readable_eye_text=False))
write(R/'REQUEST_DRAFT_1039.json',dict(status='NO_JOB_NEEDED_NOT_SUBMITTED',
      reason='All1534entries fit the23.4minute quotient estimate, but Stage2forbids theEye census and any survivor decoder. Initial offsets add no distinct roots, so no deferred computation remains.',
      job_requests=0,queue_paths_accessed=0))
rv=read(R/'RESERVATIONS1039.json');rv['status']='PASS_FOUR_FRESH_ENGLISH_RESERVED_UNPLANTED'
rv['actual_use_audit']='The12selected book descriptors are only1035reservations,publicfetchreceipts,or sourcehashaudit. The sole selectedIDsfield is1035reserved_ids; no selected book is in an audited used_ids field.1035GATE1035records gate_books_planted0. No1039gate is generated.'
rv['selected_used_ids_conflicts']=[s for s in rv['selected_id_fields'] if 'used' in s['field'].lower()]
assert not rv['selected_used_ids_conflicts']
rv['prior_unplanted_receipt']=pin(ROOT/'results/cl_short_1035_20261104/GATE1035.json')
write(R/'RESERVATIONS1039.json',rv)
# Historical count metadata only. No archived ciphertext, nulls, answers or raw
# solver packets are read. The proof transfers the model, not a new experiment.
h=read(ROOT/'results/skeleton_census_1034_20261105/CENSUS1034.json')
write(R/'HISTORICAL_TRANSFER1039.json',dict(status='ALGEBRAIC_TRANSFER_ONLY_NO_NEW_EYE_CENSUS',
      proof=pin(R/'DOMAIN1039.json'),skeleton_counts_metadata=pin(ROOT/'results/skeleton_census_1034_20261105/CENSUS1034.json'),
      skeleton_summary=h,scope='Only the published narrow-root counts are reproduced here. Common initial rotations preserve exactly every legal completion of every skeleton, so these forms acquire no extra survivor. This is not fresh evidence and supplies no newSIGNALtest.',
      eye_payload_read_or_hashed=False))
clock('stage3_not_admitted',LOW_POWER=True,eye_calls=0,gate_calls=0)
