"""Preserve the uncredited first cohort before any replacement writes."""
from runtime898 import *
import shutil

def archive():
    assert (ROOT/'GATE_SEAL.json').exists(),'FIRST_COHORT_NOT_JOINED_AND_SEALED'
    assert (ROOT/'GATE.json').exists(),'RECOUNT_FIRST_COHORT_BEFORE_ARCHIVE'
    t=time.monotonic();freeze=read('GATE_FREEZE.json');target=G/'exposed_gate_frozen_sources';target.mkdir(exist_ok=False)
    for name in freeze['pins']:shutil.copy2(ROOT/name,target/name)
    for name in ['GATE_PROTOCOL.md','GATE_FREEZE.json','GATE_INPUT_COMMITMENT.json','GATE_SEAL.json','GATE.json']:
        shutil.copy2(ROOT/name,ROOT/('EXPOSED_'+name))
    for suffix in ['inputs','answers','outputs']:
        shutil.copytree(G/f'gate_{suffix}',G/f'exposed_gate_{suffix}')
    shutil.copy2(G/'gate_INPUTS.json',G/'exposed_gate_INPUTS.json')
    x=read('EXPOSED_GATE.json');x.update(disqualified=True,credit='NONE: executor opened one answer before whole-cohort sealing. All16 rows are diagnostic only; no owner gate credit.')
    dump('EXPOSED_GATE.json',x)
    dump('REPLACEMENT_SETTINGS.json',{'seed_base':89807000,'per_record_cap_seconds':110,'unchanged':['B2 model','A27/A30','source books and85–100% interval','score and thresholds','solver enumeration and selection','all null types'],'reason':'Replace the entire exposed cohort with fresh keys. Reduce only the per-record time cap from120 to110 seconds to preserve the global60-minute machine and verification reserve.'})
    machine('archive_exposed_cohort',time.monotonic()-t);checkpoint('exposed_gate_archived')
if __name__=='__main__':archive()
