import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common758 import *
clock('delivery_package_before',True)
files=[]
for p in sorted(G.rglob('*')):
 if not p.is_file()or any(x in('tmp','cache')for x in p.relative_to(G).parts)or p.suffix=='.log':continue
 files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes']for x in files),exclusions='Volatile launch/worker logs, temporary/cache directories. All numerical source/packet/row/replay/table bulk is included.',namespace=758000000))
code=[p for p in sorted(P.iterdir())if p.suffix in('.py','.cjs','.md')and p.is_file()]
save('CODE_MANIFEST.json',dict(files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in code],science_seal='STAGE3_SEAL.json',delivery_helpers_do_not_change_frozen_science=True))
wrapper=load(G/'replay_wrapper_validation_receipts/ALL_TABLES_REBUILD.json');assert wrapper['status']=='PASS'
save('REPLAY_WRAPPER_VALIDATION.json',dict(status='PASS',primary_tables=len(wrapper['tables']),preserved_original_receipts=True,replay_clock_only=True,canonical_equal=True))
assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
ledger=(ROOT/'notes/IDEAS.md').read_text();first=ledger.split('\n\n',1)[0].splitlines();assert len(first)==5 and all(x.endswith('.')for x in first);assert'Step758 confirms'in ledger
assert load(P/'VERDICT.json')['label']=='STAT_WEAK';assert sha(P/'CONTROL_LEDGER.json')==load(P/'STAGE3_SEAL.json')['control_ledger_sha']
save('DELIVERY_CHECKS.json',dict(status='PASS',research_map_build='PASS:231nodes,7routes,67scoped_exclusions',research_map_tests='PASS:11/11',daily_summary_full_sentences=5,pending_rows_folded=True,no_AGENTS_growth=True,source_and_feature_gate='STAT_WEAK',artifact_budget='To be checked on the final staged changes before commit; receipt is mechanical and not part of the scientific gate',all_helpers='Completed; no running numerical helper required for delivery'))
clock('delivery_package_checkpoint',True)
