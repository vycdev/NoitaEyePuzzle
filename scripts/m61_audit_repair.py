"""Fresh serialization controls after the audit's tuple/list comparison crash."""
from m61_common import *
from m61_models import encode,inverse
from m61_card import card
from m61_screen import quotient_source
from m61_card_independent import noncommuting,triangles,closures
def main():
 checkpoint('stage5_before_fresh_serialization_controls');start=time.monotonic();rows=[]
 for i in range(4):
  pt,_=quotient_source(940193000+i);key=[3,4,5,6];ct=encode('A4',key,pt);assert inverse('A4',key,ct)==pt
  c,H=card(ct);serialized=json.loads(canon(H));assert H!=serialized and digest(H)==digest(serialized)
  before=(noncommuting(H)[0],triangles(ct,H)[:2],closures(ct,H)[0]);after=(noncommuting(serialized)[0],triangles(ct,serialized)[:2],closures(ct,serialized)[0]);assert before==after
  assert (c['noncommuting'],(c['triangle_agreements'],c['triangle_failures']),c['closures'])==before
  rows.append(dict(index=i,source_seed=940193000+i,exact_canonical_roundtrip=True,independent_counter_values_unchanged=True,plaintext_recovered=1027))
 repairs=read(R/'REPAIRS.json');repairs.append(dict(stage='stage5_first_audit',fault='Audit compared native arrow tuples with their JSON list representation using Python object equality; assertion fired before any scientific counter comparison.',scope='Verification adapter only. Frozen packets, production counters, hypotheses, nulls and screen decision unchanged.',repair='Compare canonical JSON digests, preserving every ordered value.',fresh_controls=rows,subsequent_fixed_cohort_audit='m61_verify.py rerun required; no reseeding of frozen pilot.'))
 write(R/'REPAIRS.json',repairs);write(R/'AUDIT_REPAIR_CONTROLS.json',dict(label='PASS',rows=rows));charge('stage5_initial_failed_audit_and_fresh_serialization_controls',time.monotonic()-start+1);checkpoint('stage5_fresh_serialization_controls_complete')
if __name__=='__main__':main()
