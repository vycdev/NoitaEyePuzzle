"""Preserve the uncredited seed-overlap cohort; refreeze without score selection."""
from ed1286_common import *
def run():
    clock('seed_correction_archive_before')
    old=G/'seed_overlap_preserved'
    assert read(R/'SEED_CORRECTION.json')['primary_algorithm_unchanged']
    # Call only after the first controller has returned and reaped its children.
    for name in ('STAGE1.json','STAGE2.json','PILOT_PROGRESS.json','PROTOCOL.json'):
        if (R/name).exists():shutil.copyfile(R/name,old/name)
    if (G/'ROWS.jsonl').exists():(G/'ROWS.jsonl').rename(old/'ROWS.jsonl')
    (G/'plants').rename(old/'plants');(G/'plants').mkdir()
    proto=read(R/'PROTOCOL.json')
    proto['pilot']['seeds']='Corrected before any score inspection: pilot1286400000000 + I(FI)*100000000 + index0..9; C0nd references1286600000000 + I(FI)*100000000 + index0..199; main1286800000000 + I(FI)*100000000 + index. Distinct ranges; paired text across laws. Algebra1286300000000 unchanged.'
    proto['seed_correction']=pin(R/'SEED_CORRECTION.json')
    dump('PROTOCOL',proto)
    dump('SEED_ARCHIVE',dict(original_rows=sum(1 for _ in (old/'ROWS.jsonl').open()),original_rows_pin=pin(old/'ROWS.jsonl'),original_summary=pin(old/'STAGE1.json'),original_freeze=pin(old/'PLANT_FREEZE.json'),original_protocol=pin(old/'PROTOCOL.json'),power_credit=0,selection_basis='Seed arithmetic alone, correction committed to receipt before inspecting scores. Whole cohort retained. No outcome-dependent plant selection.',own_controller_stop_attempt='Targeted pgrep unavailable: sysmond service not found. No process was signalled; the own controller finished normally, all children reaped.',same_stage1_clock=True))
    # Stage0's original statistic freeze remains available at its exact hash.
    shutil.copyfile(old/'PROTOCOL.json',R/'STAGE0_PROTOCOL.json')
    x=read(R/'STAGE0.json');x['protocol']=pin(R/'STAGE0_PROTOCOL.json');dump('STAGE0',x)
    from ed1286_pilot import freeze
    freeze();clock('seed_correction_refrozen')
if __name__=='__main__':run()
