"""Apply the predeclared admission conditions, never bypass them."""
from cr1033_common import *
stage=sys.argv[1];clock('stage'+stage+'_decision_before')
census=read(R/'CENSUS1033.json');survivors=[s for s in census['rules']if s['status']=='COMPLETE'and s['eye_surviving_entries']]
if stage=='3':
 assert not survivors,'Survivors require the directed four-case power pilot; do not use this no-survivor closeout.'
 write(R/'PILOT1033.json',dict(status='UNRUN',reason='NO_EYE_SURVIVORS',admission='Stage3 is allowed only for a rule with Eye survivors; all five frozen-menu censuses are LEGALITY_EMPTY.',positive_calls=0,null_calls=0,plants_generated=0,truths_revealed=0,larger_study=False))
elif stage=='4':
 assert read(R/'PILOT1033.json')['reason']=='NO_EYE_SURVIVORS'
 write(R/'GATE1033.json',dict(status='NOT_ADMITTED',reason='No Stage3 pilot is admitted, so none passes3of4. Owner98percent plus proven-equivalence gate unchanged.',plants_generated=0,calls=0,reserved_books_used=[],used_ids=[]))
elif stage=='5':
 assert read(R/'GATE1033.json')['status']=='NOT_ADMITTED'
 write(R/'EYE_RUN1033.json',dict(status='UNRUN',reason='No rule has a frozen-menu survivor and no owner gate passes. Stage2 authorized counts-only census is distinct from fitted naming.',Eye_naming_calls=0,Eye_parent_null_naming_calls=0,readable_texts=0,request_draft='NOT_NEEDED: all five rules fully censused; no gated survivor search exists.'))
else:raise ValueError(stage)
clock('stage'+stage+'_complete',unrun=True,reason='NO_EYE_SURVIVORS')
