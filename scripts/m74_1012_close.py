"""Compact final inventory and stage1012 closeout receipt; no research calls."""
from m74_1012_common import *

def main():
 clock('stage5_artifact_close_before')
 # All earlier failed D2 counters were pre-pilot and had literal zero totals.
 write(R/'D2_PRECHECKS1012.json',dict(pre_pilot=True,cells=[dict(book=29622,representation='R1',A=27,total=0),*list(dict(book=bid,representation=rep,A=A,total=0)for bid,reps in [(29622,['R2']),(10,['R1','R2'])]for rep in reps for A in [27,30])],sources={str(bid):sha(G/'books'/f'pg{bid}.txt')for bid in[29622,10]},qualification='R1/A30 of the first BCP attempt was not reached after the A27zero; no invented count for that unrun cell',admission='PG100R1 first complete naturalD2source; fixed before pilots'))
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and not any(n in p.relative_to(G).parts for n in ['tmp','cache']):files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 chunks=[]
 for i in range(0,len(files),400):
  p=R/f'GENERATED_MANIFEST1012_{i//400:02}.json';write(p,dict(files=files[i:i+400]));chunks.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST1012.json',dict(files=len(files),bytes=sum(x['bytes']for x in files),shards=chunks,excluded='tasktmp/cache internals only',reproduce='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/m74_1012_regenerate.py',recount='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/m74_1012_recount.py',dependencies='Python3.12 standard library; byte-pinned1004 native executables/tables, included in ignored taskscope; no installation',sourceURLs=read(R/'POWER_BOOKS1012.json')['books'],seeds=dict(skeleton=1012010000,D1base=1012100000,powerbase=1012200000),metadata_observation='SOURCE_METADATA_AUDIT1012 pins the exact then-readable files; a fresh clone audit may differ as other lanes add receipts'))
 stage=clock('stage5_final_checkpoint',all_own_helpers_finished=True)
 assert stage['machine_seconds']<13200 and stage['awake_seconds']<14400
 write(R/'CLOSEOUT1012.json',dict(**stage,recount_sha256=sha(R/'RECOUNT1012.json'),regeneration_sha256=sha(R/'REGENERATION1012.json'),report_sha256=sha(ROOT/'notes/MARATHON74_FORM_SKELETON_20261104.md'),pending_sha256=sha(ROOT/'notes/pending/step1012_IDEAS_ROWS.md'),generated_manifest_sha256=sha(R/'GENERATED_MANIFEST1012.json'),owner_gates=0,eye_calls=0,null_calls=0,readable_eye=False,scientific_status='SKELETON_PROVED_POWER_PASS_GATE_BLOCKED_RULE_SOURCE_PROVENANCE',source_concurrency_qualification=True,delivery_steps_remaining='stage own files, artifact budget, commit/push; same time ceilings continue',shared_ledger_map_readme_agents_untouched=True,forbidden_concurrent_contents_untouched=True))
 print(canon(dict(files=len(files),bulk_bytes=sum(x['bytes']for x in files),awake_minutes=stage['awake_seconds']/60,machine_minutes=stage['machine_seconds']/60)))
if __name__=='__main__':main()
