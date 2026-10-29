#!/usr/bin/env python3
import datetime,hashlib,json,platform,sys
from pathlib import Path
R=Path(__file__).resolve().parent
assert sys.version_info[:2]==(3,12)
def read(n):return json.loads((R/n).read_text())
assert read('PIN_CHECK.json')['all_match']
assert not read('LAG_IDENTITY_AUDIT.json')['failures']
assert read('PHYSICAL.json')['all_pass'] and read('STRUCTURE_AUDIT.json')['all_match']
assert read('O3_WINDOW_AUDIT.json')['all_match'] and read('O3_MARGINAL_AUDIT.json')['all_match']
assert not read('SCALAR_AUDIT.json')['discrepancies_over_1e-9']
assert read('PYTHON_REPLAY.json')['identical']
c=read('CAPABILITY.json')['checks'];assert c['planted_flips']['total']==32 and len(c['rejected_corruptions'])==9
assert read('COMPARATOR_REHEARSAL.json')['corrupt_field_detected']
files=['engine.py','oracle_rng.py','fast_oracle.py','pipeline.py','historical_compare.py','summary_compare.py','fixtures269.py','build_rows.py','o3_marginal_audit.py','o3_detector.cjs','READ_ALLOWLIST.json','PIN_CHECK.json','LAG_IDENTITY_AUDIT.json','PHYSICAL.json','STRUCTURE_AUDIT.json','O3_WINDOW_AUDIT.json','O3_MARGINAL_AUDIT.json','SCALAR_AUDIT.json','PYTHON_REPLAY.json','CAPABILITY.json','COMPARATOR_REHEARSAL.json','ROWS_SEAL.json','generated/rows.jsonl','generated/full_cohort.json']
def h(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'original_conservative_start_utc':'2026-10-29T19:22:06Z','deadline_utc':'2026-10-29T22:22:06Z','python':sys.version,'platform':platform.platform(),'sha256':{p:h(p) for p in files},'rng':'Python Random; first 128 SHA256 bits big endian of 231000000|mode|cohort; 121_pair for both 121 arms; per-language trial-sorted index lists; Random.choice for replacement and Random.sample for subset; EN then FI','modes':['stratified_bootstrap','stratified_subset','unstratified_bootstrap'],'population_order':['121_TB3','121_TB6','141_TB3','148_Q4','166_TB3','124_O3'],'pilot_per_cell':64,'main_per_cell':4096,'draws_per_replicate':128,'primary':'64 EN plus 64 FI bootstrap','floor':'ceil(full cohort sample size/10)','ranks':'ceil(n_valid/40), ceil(39*n_valid/40)','success':'all count, selected-index and first32 sorted-endpoint checks; independent output and validation sealed before historical numeric files opened','forecast_rule':'1.3 times observed pilot export plus audit time times 64; retain at least 1200 seconds before conservative deadline','control':'Q4 and O3 saved synthetic populations; no fresh cohort, no Eye inputs'}
(R/'FREEZE_269.json').write_text(json.dumps(seal,indent=2)+'\n');print(json.dumps({'utc':seal['utc'],'files':len(files),'python':sys.version.split()[0]}))
