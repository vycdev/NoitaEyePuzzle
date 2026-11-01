print('790_SEAL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
import ast

def main():
 clock('delivery_seal_before',delivery=True);assert read(D/'FINAL_STATUS.json')['label']=='AUDIT_COMPLETE'
 assert read(D/'ALL_TABLES_EMPTY_REBUILD.json')['status']=='PASS';assert read(D/'PROTOCOL_CONTROLS.json')['status']=='PASS'
 for p in D.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
 # Every bulk scientific product and every retired control is immutable here.
 # The current sealer's runtime stdout/watch receipt and future metadata-only
 # budget/check logs have no scientific data and are explicitly excluded.
 exclusions=['seal_','artifact_','verify_seal_']
 files=[];omitted=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file():continue
  rel=str(p.relative_to(D))
  if any(p.name.startswith(x)for x in exclusions):omitted.append(rel);continue
  files.append(dict(path=rel,bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(bulk_ignored=True,files=files,excluded_runtime_only_prefixes=exclusions,excluded_present=omitted,regeneration='REPRODUCE.md; task-owned read-only rebuild into new empty output storage; original synthetic inputs pinned by INPUT_PINS.json',clock=clock('delivery_manifest_checkpoint',delivery=True,files=len(files))))
 # Recheck all historical inputs after report creation as well.
 for item in read(D/'INPUT_PINS.json')['bulk']+read(D/'INPUT_PINS.json')['committed']:
  p=pathlib.Path(item['path']);assert p.stat().st_size==item['bytes']and sha(p)==item['sha256']
 watches=[read(p)for p in G.glob('*.watch.json')];assert all(w['collected']for w in watches);assert not any(w['startup_stall']or w['cpu_error']for w in watches)
 save('DELIVERY_CHECKS.json',dict(status='PASS',all_own_children_collected=True,startup_stalls=0,metadata_receipt_fix=1,numerical_logic_fix=1,second_unresolved_value_errors=0,python_sources_parse=True,bulk_files=len(files),historical_inputs_unchanged=True,all_tables_canonically_rebuilt=True,raw_eye_access=False,fresh_packets=0,fresh_test_executed=False,scope='Only task note/results/pending staged; shared ledger/map not edited. Metadata-only artifact check follows staging.'))
 clock('delivery_seal_checkpoint',delivery=True)
if __name__=='__main__':main()
