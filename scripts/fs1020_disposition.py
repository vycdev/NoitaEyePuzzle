"""Explicit gate/Eye disposition after a failed frozen power pilot."""
from fs1020_common import *

def main():
    primary=read(R/'PILOT1020.json');secondary=read(R/'SECONDARY1020.json')
    passed=[dict(consumer='A4_188_e1',**r)for r in primary['roles']if r['pass_pilot']]+[r for r in secondary['cells']if r['pass_pilot']]
    if passed:
        print(canon(dict(status='FRESH_GATE_REQUIRED',passing=passed)),flush=True)
        raise SystemExit(3)
    checkpoint('stage3_before_skipped')
    rule='At least3/4 fresh plants at98%+, every residual in a certified ciphertext-equivalence class, legal complete key and exact all-message reencryption; every matched negative exhaustive EMPTY. Freeze and push before generating plants.'
    write(R/'GATE1020.json',dict(status='NOT_ADMITTED_POWER_FAILED',frozen=False,reason='No role/consumer passes the previously frozen power rule.',passing_variants=[],plant_count=0,null_count=0,native_calls=0,owner_rule=rule,first_plant_price_ceiling_seconds=2700,not_an_owner_gate_failure='No gate was generated or run; failed recovery pilots are UNKNOWN for family exclusion.'))
    checkpoint('stage3_skipped_checkpoint',gate_calls=0)
    checkpoint('stage4_before_skipped')
    menus=[];tt=read(ROOT/'results/tolerant_windows_1015_20261104/MENU1015.json')
    for m in tt['arms']:
        for role in ['CT','KEY']:
            if role=='KEY'and m['A']==27:continue
            total=m['real']+m['D1']+m['D2'];menus.append(dict(consumer='A4_188_e1',role=role,A=m['A'],path=m['path'],sha256=m['sha256'],first_unstarted_rank=1,last_unstarted_rank=total,count=total,cap_seconds=60,admitted=False))
    lm=read(LANE3/'results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json')
    for m in lm['menus']:
        for role in ['CT','KEY']:
            if role=='KEY'and m['A']==27:continue
            for consumer in ['LDS_151','ANNEAL_151']:
                total=m['eligible_real']+m['D1'];menus.append(dict(consumer=consumer,role=role,A=m['A'],path=m['path'],sha256=m['sha256'],first_unstarted_rank=1,last_unstarted_rank=total,count=total,cap_seconds=300,uncalibrated_entries_not_added=m['uncalibrated'],admitted=False))
    write(R/'EYE_RUN1020.json',dict(status='NOT_FROZEN_NO_PASSING_GATE',frozen=False,packet_sha256=read(R/'PINS.json')['packet_hash'],c0=C0,null_seed_law='1020900000+4*j+i',null_count_per_variant=4,null_law='Unchanged959keep-c0 masks, isomorphs, histograms, forks and full framed borders.',budget_seconds_per_admitted_variant=2400,menus=menus,gate_freeze_and_push_before_plants_required=True,eye_arrays_parsed=False))
    write(R/'EYE_RESULT1020.json',dict(status='NOT_RUN_NO_GATE',eye_calls=0,eye_parent_null_calls=0,keys=0,caps=0,readable_Eye_text=False,packet_arrays_parsed=False,packet_hash_only=True,source_tuned_to_Eyes=False))
    write(R/'REQUEST_DRAFT_1020.json',dict(status='UNADMITTED_NOT_REQUEST_READY',submitted=False,gate_eligible_remaining_calls=0,menus=menus,rule='These are exact untouched menu ranks, not gate-admitted work. No failed, capped or unrun pilot supplies Eye authorization. A changed method/source information task must receive fresh frozen power and owner-gate controls before any actual-input fit.',menu_geometry_sha256=sha(R/'MENU_GEOMETRY1020.json')if(R/'MENU_GEOMETRY1020.json').exists()else None))
    checkpoint('stage4_skipped_checkpoint',eye_calls=0,eye_parent_null_calls=0)
if __name__=='__main__':main()
