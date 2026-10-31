from core752 import *

def manifest():
 clock('delivery_manifest_before',True);assert load(P/'VALIDATION.json')['status']=='PASS';assert load(P/'EXTRA_REBUILD.json')['status']=='PASS'
 # Source-only Python caches accidentally created during initial harness setup are
 # own artifacts; retain them under ignored bulk rather than stage them.
 if (P/'__pycache__').exists() and not(G/'initial_pycache').exists():(P/'__pycache__').rename(G/'initial_pycache')
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and p.suffix!='.log':files.append(dict(path=str(p.relative_to(P)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(status='PASS',files=files,bytes=sum(x['bytes']for x in files),root='results/map_corner_confirm_20261031/generated',regeneration='REPRODUCE.md and replay752.py; bulk remains ignored; volatile operational logs excluded'))
 checkpoints={}
 for n in ('STAGE0_CHECKPOINT.json','STAGE1_CHECKPOINT.json','STAGE2_CHECKPOINT.json','STAGE3_CHECKPOINT.json','STAGE4_CHECKPOINT.json','STAGE5_CHECKPOINT.json'):checkpoints[n]=load(P/n)
 clocks=[json.loads(l)for l in(P/'CLOCK.jsonl').read_text().splitlines()];firstsite=next(x for x in clocks if x['stage']=='stage1_before');checks=dict(stage0_including_setup_seconds=firstsite['awake_seconds'],stage1_seconds=checkpoints['STAGE1_CHECKPOINT.json']['seconds_including_original_power_and_optimization'],stage2_seconds=checkpoints['STAGE2_CHECKPOINT.json']['seconds'],stage3_seconds=checkpoints['STAGE3_CHECKPOINT.json']['seconds'],stage4_seconds=checkpoints['STAGE4_CHECKPOINT.json']['seconds'],stage5_seconds=checkpoints['STAGE5_CHECKPOINT.json']['seconds'])
 caps=dict(stage0_including_setup_seconds=1200,stage1_seconds=1800,stage2_seconds=900,stage3_seconds=4500,stage4_seconds=1800,stage5_seconds=900);assert all(checks[k]<=caps[k]for k in checks),(checks,caps)
 save('STAGE_BUDGET_AUDIT.json',dict(status='PASS',seconds=checks,caps=caps,hard_awake_cap=12600,delivery_reserve=1500,all_task_start=START.isoformat(),checkpoints=checkpoints))
 source_manifest={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))for p in P.iterdir()if p.is_file()and p.suffix in('.py','.cpp','.cjs')};save('CODE_MANIFEST.json',dict(files=source_manifest,critical_science_audit='FROZEN_SCIENCE_AUDIT.json',native_equal_arithmetic_controls=['NATIVE_CLOSURE_CONTROL.json','NATIVE_FILTER_CONTROL.json']))
 clock('delivery_manifest_checkpoint',True)

def research_seal():
 clock('research_seal_before');assert load(P/'VALIDATION.json')['status']=='PASS';assert load(P/'EXTRA_REBUILD.json')['status']=='PASS';save('RESEARCH_SEAL.json',dict(status='SEALED',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),main_sha256=sha(P/'MAIN_TABLES.json'),site_sha256=sha(P/'SITE_STRUCTURE.json'),placement_sha256=sha(P/'PLACEMENT_RESULT.json'),repairs_sha256=sha(P/'REPAIRS.json'),next_research='No furtherresearch inthisrun; remainingledger/map/Git work administrative only.',no_raw_Eye_read_hash=True,no_solver_or_fit=True));clock('research_seal_checkpoint')
if __name__=='__main__':
 if sys.argv[1]=='seal':research_seal()
 elif sys.argv[1]=='manifest':manifest()
