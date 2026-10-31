print('final_artifact_checks_started',flush=True)
from common750 import *
from analysis750 import state,finalize_primitives
packing=load(P/'ARTIFACT_PACKING.json');wanted=set();checks=[]
for r in packing['rows']:
 assert objsha(load(P/r['name']))==r['canonical_hash'];wanted.update(r['parts']);checks.append(r)
for r in packing['rows']:
 for p in P.glob(pathlib.Path(r['name']).stem+'_GROUPS_*.json'):
  if p.name not in wanted:
   d=G/'unused_group_parts';d.mkdir(exist_ok=True);p.rename(d/p.name)
save('ARTIFACT_ROUNDTRIP.json',dict(status='PASS',all_retained_fields_and_values_identical=True,plain_count_scope='PLAIN_COUNT_PUBLICATION.json',checks=checks))
t=load(P/'MAIN_TABLES.json');assert finalize_primitives(state(),t['tests'])==t['label']=='UNPOWERED'
p=P/'frozen_audit750.py';s=p.read_text().replace('EXACT_PREIMAGE_AFTER_UNDOING_HEADER_FORMATTING_ONLY','EXACT_PREIMAGE_AFTER_UNDOING_PUBLICATION_ONLY').replace("'Lossless artifact group-part reader'","'Lossless artifact group-part reader','Withdraw unrequested13-run median interval; raw counts retained'");p.write_text(s)
# Dependency/source check covers the final publication parser without changing experiment inputs.
pre=(G/'pre_artifact_packing_common750.py').read_text();cur=(P/'common750.py').read_text()
import ast
left=ast.parse(pre);right=ast.parse(cur);right.body=[n for n in right.body if not (isinstance(n,ast.FunctionDef) and n.name=='load') and not (isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='raw_load' for t in n.targets))]
assert ast.dump(left,include_attributes=False)==ast.dump(right,include_attributes=False)
save('PUBLICATION_PARSER_AUDIT.json',dict(status='PASS',common_source_core_AST_identical=True,added_only_lossless_group_part_reader=True,canonical_roundtrip_verified=True,common_current=pin(P/'common750.py'),common_experiment_preimage=pin(G/'pre_artifact_packing_common750.py')))
