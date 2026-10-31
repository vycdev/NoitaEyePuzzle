import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
from reduce757 import finalizer
z=load(P/'FINAL_TABLES.json');rows=list(stream(G/'main/rows.jsonl'));rebuilt=finalizer(json.loads(canon(rows)),list(z['cells']),stage='main');assert canon(z)==canon(rebuilt)
empty=G/'final_delivery_control_rebuild';empty.mkdir(exist_ok=False);save('FINAL_TABLES.json',rebuilt,empty)
assert canon(load(empty/'FINAL_TABLES.json'))==canon(z)
first=load(G/'main_tables/tables.json');assert first['groups']==z['groups'] and first['cells']==z['cells'] and first['verdict']==z['verdict']
save('FINAL_CONTROL_STATE_REBUILD.json',dict(status='PASS',current_sealed_repair_state_used=True,postblock_no_value_fixes=len(z['state']['repairs']['postblock_no_value']),wrong_value_logic_fixes=len(z['state']['repairs']['wrong_value_logic']),complete_current_table_canonical_JSON_equal=True,all_numeric_tables_labels_and_intervals_equal_first_empty_rebuild=True,all2000_resample_arrays_unaffected_by_control_metadata=True,initial_state_rebuild_preserved='PRODUCTION_TABLE_STATE_REBUILD.json',empty_directory=str(empty.relative_to(ROOT))))
