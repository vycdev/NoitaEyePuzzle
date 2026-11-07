"""Mechanical frozen-reader initialization repair, then remaining owned stages."""
from fs1182_common import *
import fs1182_stage4 as stage

frozen=pin(R/'FREEZE1182.json')
assert not (R/'EYE_IMPORT1182.json').exists()
for item in read(R/'FREEZE1182.json')['files']:
    assert pin(ROOT/item['path'])==item
stage.SHA=PACKET_SHA
original_import=stage.import_once
access=[dict(attempt=1,status='FAILED_BEFORE_PARSE_OR_SOLVE',source='results/c1k1_eye_run_20261102/generated/EYE_INPUT.json',content_reads=1,hash_validation_completed=False,reason='The reused reader lacked its SHA global; read_bytes and hash calculation preceded NameError.')]
write(R/'EYE_ACCESS_ATTEMPTS1182.json',dict(attempts=access,scientific_queries_before_repair=0))
write(R/'FREEZE_READER_REPAIR1182.json',dict(original_freeze=frozen,repair='Bind the reused reader SHA global to the identical PACKET_SHA already frozen by the owner protocol.',model_solver_seed_budget_changes=False,scientific_queries_before_repair=0,bootstrap=pin(Path(__file__)),first_failed_access_after_pushed_freeze=True))

def resumed_import():
    assert pin(R/'FREEZE1182.json')==frozen
    packet,receipt=original_import()
    access.append(dict(attempt=2,status='SUCCESS',source=receipt['path'],content_reads=1,sha256=receipt['sha256']))
    write(R/'EYE_ACCESS_ATTEMPTS1182.json',dict(attempts=access,total_content_reads=2,successful_imports=1,scientific_queries_before_repair=0))
    return packet,receipt|dict(content_reads=2,successful_imports=1,failed_preparse_accesses=1,reader_repair=pin(R/'FREEZE_READER_REPAIR1182.json'))

stage.import_once=resumed_import
stage.main()
subprocess.run([PY,'scripts/fs1182_power_physical.py'],check=True)
assert child('scripts/fs1182_regenerate.py',[G/'tmp/regen_check'],30,'independent_table_regeneration')['reason']=='EXIT'
assert child('scripts/fs1182_replay.py',[],180,'stage5_independent_replay')['reason']=='EXIT'
from fs1182_replay import resources
write(R/'RESOURCES1182.json',resources())
