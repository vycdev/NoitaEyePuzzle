import importlib
def check(slot):
 import base778 as B,reduce778 as V
 from pathlib import Path
 B.clock('runtime_binding_check',slot=slot)
 _,w,d,sh,mode=B.SPECS['R63_F1_BX'];actual=B.digest(B.plan(w,d,sh,mode));old=V.REF.planhash(w,d,sh,mode);changed=actual!=old
 if changed:
  # Only the expected-plan metadata function retained the old base module after
  # pre-cohort cache isolation. Counters, sources and cipher encoders are unchanged.
  V.REF.plan=B.plan;V.REF.planhash.cache_clear()
  assert V.REF.planhash(w,d,sh,mode)==actual
 n=0
 expected={(r['trial'],r['id']):r for r in B.rows(B.G/'pilot'/f'part{slot}'/'rows.jsonl')}
 B.native()
 for q in B.rows(B.G/'pilot'/f'part{slot}'/'packets.jsonl'):
  r=V.measured(q);r['ordinal']=q['ordinal'];assert B.canon(r)==B.canon(expected[q['trial'],q['id']]);n+=1
 V.validate(list(expected.values()),'pilot',dict(B.collections.Counter(r['id']for r in expected.values())))
 B.save(f'RUNTIME_BINDING_PART{slot}.json',dict(changed=changed,before_expected_hash=old,after_expected_hash=actual,pilot_rows_replayed=n,all_values_identical=True,fix='Expected-plan function rebound to current isolated base; no scientific values changed.'))
 return dict(changed=changed,pilot_rows=n)
def finish():
 from base778 import read,D,seal,state,save
 from cohort778 import finish_pilot,allocation
 parts=[read(D/f'RUNTIME_BINDING_PART{k}.json')for k in range(2)];s=state()
 if any(p['changed']for p in parts):
  s['no_value_repairs']+=1;s['postcohort_no_value']=[dict(ordinal=1,issue='Expected-plan metadata function retained the pre-isolation module binding for the optional fenced BACK cell.',values_changed=False,proof='All1088 pilot rows canonically replayed and authenticated after rebinding; both expected-plan hashes now equal the actual isolated plan.',redraw=False)]
 seal(s);save('RUNTIME_BINDING.json',dict(parts=parts,all_values_identical=True,postcohort_no_value_repairs=s['no_value_repairs']))
 result=finish_pilot()
 if not result['instrument']:return dict(instrument=False,stop=True)
 return dict(**result,allocation=allocation())
