"""Enforce the explicit source-provenance boundary; creates no gate plant."""
from m74_1012_common import *

def main():
 clock('stage3_gate_precondition_before')
 p=read(R/'POWER1012.json');assert p['complete']
 base=read(R/'SOURCE_BASELINE1012.json');full=read(G/'SOURCE_BASELINE_FULL1012.json')
 forbidden=[s for s in full['prohibited_metadata_not_read']if '/results/tolerant_gate98_1011_'in s or '/results/finnish_wordstart_1009_'in s]
 assert forbidden and base['cannot_certify_forbidden_reservations']
 # The exact prompt simultaneously demands full1009/1011 reservation coverage
 # and forbids those paths. Only a separate allowed metadata release can fill
 # this evidentiary gap; downloading additional books cannot establish it.
 available_notes=['notes/FINNISH_WORDSTART_CRIBS_20261104.md','notes/JOINT_TOLERANT_BOUND_20261104.md','notes/NATURAL_PIPELINE_REDTEAM_20261104.md','notes/TOLERANT_BOUND_20261104.md','notes/TOLERANT_CRIB_CONSUMER_20261104.md']
 write(R/'GATE_PRECONDITION1012.json',dict(status='BLOCKED_RULE_SOURCE_PROVENANCE',pilot_passed=sum(x['passed']for x in p['families']),permitted_manifest_count=base['files'],excluded_forbidden_concurrent_manifest_count=len(forbidden),forbidden_names_sha256=digest(forbidden),available_source_notes={s:sha(ROOT/s)for s in available_notes},owner_gates_attempted=0,gate_plants_generated=0,gate_source_IDs=[],reason='Cannot certify books unused by1009/1011: the prompt requires their reservations but forbids all corresponding result paths; permitted notes do not export complete IDs/hashes/reservations. This provenance cannot be regenerated from public books.',required_external_artifact='source-only ID/raw/normalized/collapsed hash and reservation-status release outside every prohibited path',not_a_recovery_failure=True))
 clock('stage3_gate_precondition_blocked',gates=0,plants=0)
if __name__=='__main__':main()
