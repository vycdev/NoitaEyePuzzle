"""Final scope, artifact, dependency and budget receipts; no experiments."""
from m67_974_common import *
import ast,platform

def closeout_clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);row=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),machine_seconds=used(),closeout_only=True,after_awake_limit=(now-START).total_seconds()>12600)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(canon(row)+'\n')
 print(canon(row),flush=True)

def main():
 closeout_clock('mandatory_closeout_before')
 sources=sorted((ROOT/'scripts').glob('m67_974_*.py'))
 for p in sources:ast.parse(p.read_text())
 staged=subprocess.check_output(['git','diff','--cached','--name-only'],text=True).splitlines()
 allowed=lambda p:p.startswith('scripts/m67_974_')or p.startswith('results/marathon67_974_20261103/')or p in ['notes/MARATHON67_20261103.md','notes/pending/step974_IDEAS_ROWS.md']
 assert staged and all(allowed(p)for p in staged),('OUT_OF_SCOPE_STAGE',staged)
 diff=subprocess.run(['git','diff','--cached','--check'],capture_output=True,text=True);assert diff.returncode==0,diff.stdout+diff.stderr
 budget=subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],capture_output=True,text=True);assert budget.returncode==0,budget.stdout+budget.stderr
 rec=read(R/'RECOUNT.json');assert rec['label']=='PASS'and rec['full_domain_censuses']==136 and rec['depth_batches']==144 and rec['certificates']==240
 eyes=read(R/'EYE_RESULTS.json')['rows'];assert len(eyes)==8 and all(r['label']=='EYE_EMPTY'and r['eye_calls']==1 for r in eyes)
 env={n:os.environ[n]for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']}
 assert set(env.values())=={'1'}
 write(R/'FINAL_CHECKS.json',dict(label='PASS',python=sys.version,executable=sys.executable,architecture=platform.machine(),clang_version=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],library_threads=env,python_sources_parsed=len(sources),staged_paths=staged,all_staged_paths_owned=True,diff_check='PASS',artifact_budget_output=budget.stdout,private_fixture_or_historical_eye_answer_access=False,shared_ledger_map_readme_agents_edited=False,research_map_build_run=False,package_installation=False,helpers='All numerical helpers are synchronous own children; no resident helper or long-job intervention. This finalizer exits after writing receipts.'))
 closeout_clock('mandatory_closeout_checkpoint')
 now=datetime.datetime.now(datetime.timezone.utc);write(R/'FINAL.json',dict(label='RESEARCH_COMPLETE_END_TO_END_TIME_LIMIT_MISSED',scientific_finish_utc='2026-11-03T13:00:44.507144+00:00',scientific_awake_minutes=4810.507144/60,unexplained_post_research_gap=True,end_to_end_time_limit_met=False,start_utc=START.isoformat(),finish_receipt_utc=now.isoformat(),awake_minutes=(now-START).total_seconds()/60,machine_minutes=used()/60,awake_limit_minutes=210,machine_limit_minutes=180,proposal_count=8,scoped_new=5,nominal_key_bits=read(R/'PROPOSALS.json')['key_bits'],pilot_plants_exact=16,gate_plants_exact=32,synthetic_nulls_empty=48,eye_nulls_empty=32,report_only_nulls=160,eye_calls=8,eye_legal_keys=0,readable_eye_text=False,full_censuses_recounted=136,depth_batches_recounted=144,certificates_recounted=240,long_job_drafts=0,remaining='Git commit and push of already verified task files; timing receipt precedes that short closeout.',next='Power-test a factorized two-word glyph-naming trie with the same CL actions on fresh synthetic plants.'))
if __name__=='__main__':
 assert sys.argv[1:]==['--closeout-only'],'Explicit mandatory closeout mode required; never starts research or Eye calls.'
 t=time.monotonic()
 try:main()
 finally:charge('mandatory_artifact_git_closeout',time.monotonic()-t)
