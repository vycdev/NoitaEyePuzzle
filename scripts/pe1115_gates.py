"""Record the required fail-closed actual-input and owner-gate decisions."""
from pe1115_common import *
def main():
 p=read(R/'PILOT1115.json');pushed(R/'PILOT1115.json');clock('stage3_guard_before')
 assert p['status']!='POWERED_AND_PRICED'
 write(R/'STAGE3_GUARD1115.json',dict(status='NOT_RUN_BY_REQUIRED_RULE',blocker='Stage2 ended '+p['status']+'; POWERED_AND_PRICED is required before FREEZE1115 and any Eye packet read',freeze1115_issued=False,Eye_reads=0,Eye_hashes=0,Eye_member_census_calls=0,Eye_OPEN=0,Eye_DEAD=0,Eye_unresolved=341,counts_scope='Inherited341 unresolved; no new actual-input census or family exclusion',eye_parent_nulls_generated=0,conflict_core_count=0,leave_one_passage_out='NOT_APPLICABLE; no Eye death or core',pilot=pin(R/'PILOT1115.json')))
 clock('stage3_closed_without_access');checkpoint('stage3 guard records no authorized Eye access')
 clock('stage4_guard_before');write(R/'STAGE4_GUARD1115.json',dict(status='NOT_RUN_BY_REQUIRED_RULE',blocker='No powered/priced Stage3 or Eye-consistent member subset; fresh owner-gate cases may not be replaced by diagnostic pilot plants',fresh_plants_attempted=0,fresh_nulls_attempted=0,gate_pass=False,gate_credit=0,Eye_decodes=0,readable_Eye_text=None,owner_rule='At least3of4 fresh>=98%; every residual proved same ciphertext under legal key; whole packet exact reencryption; nulls unreadable; unique plaintext exact; protocol freeze and output seals before answers'))
 clock('stage4_closed_without_decode');checkpoint('stage4 owner gate and Eye decode remain closed')
if __name__=='__main__':main()
