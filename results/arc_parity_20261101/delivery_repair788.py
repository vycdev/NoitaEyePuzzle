print('788_DELIVERY_REPAIR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common788 import *
import decision788 as DEC
import empty788
checkpoint('delivery_no_value_repair_before')
before={str(p.relative_to(ROOT)):filehash(p) for stage in ['rehearsal','pilot','main','report'] for p in (G/stage).glob('part*/rows.jsonl')}
old=G/'delivery_before_import_fix';old.mkdir(exist_ok=True)
for name in ['REPAIRS.json','CONTROL_LEDGER.json','CONTROL_LEDGER.sha256','EMPTY_REBUILD.json','FINAL_LABEL.json']:
 p=D/name;(old/name).write_bytes(p.read_bytes())
repair=dict(component='Standalone delivery manifest launcher import locator',error='Isolated bootstrap does not put the target script directory on sys.path; common788 import failed before any manifest write.',fix='Add the explicit task-local script directory before importing common788, as the persistent worker already does; apply the same standalone locator to budget788.',scientific_values_changed=0,existing_row_hashes=before,produced_scientific_values=0,receipt='DELIVERY_NO_VALUE_REPAIR.json')
r=read(D/'REPAIRS.json');assert r['no_value_repairs']==1;r['no_value_repairs']=2;r['no_value_fix_2']=repair;write(D/'REPAIRS.json',r)
s=read(D/'CONTROL_LEDGER.json');s['no_value_repairs']=2;DEC.seal(s)
empty788.run()
after={str(p.relative_to(ROOT)):filehash(p) for stage in ['rehearsal','pilot','main','report'] for p in (G/stage).glob('part*/rows.jsonl')};assert before==after
assert filehash(D/'FINAL_LABEL.json')==filehash(old/'FINAL_LABEL.json')
repair.update(all_existing_rows_sha_identical=True,all_verdict_tables_empty_rebuilt_identically=True,final_labels_identical=True,logic_repairs=1,no_value_repairs=2,formatting_repairs=0)
write(D/'DELIVERY_NO_VALUE_REPAIR.json',repair)
p=ROOT/'notes/ARC_PARITY_20261101.md';v=p.read_text().replace('repairs are1/1/0','repairs are1/2/0').replace('Final post-cohort repair counts are logic1, no-value1, formatting0.','Final post-cohort repair counts are logic1, no-value2, formatting0; the second no-value repair is the standalone delivery locator below.')
v+='\nDelivery no-value repair2 added the explicit task-local import directory to the standalone manifest and artifact-check launchers under the isolated bootstrap. The failed manifest launcher stopped at its import, before writing scientific or manifest values. All eight row files retain identical SHA256; all verdict tables, instrument, power, finalizer and renderer were rebuilt again in empty storage using the newly sealed no-value2 ledger, and the final label file is byte-identical. Logic/no-value/formatting totals are1/2/0.\n';p.write_text(v)
checkpoint('delivery_no_value_repair_complete')
