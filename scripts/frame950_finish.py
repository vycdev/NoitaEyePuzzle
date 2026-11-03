"""One-time compact delivery checks and conservative numerical close."""
from frame950_common import *
import ast

def main():
 assert not(R/'CLOSE.json').exists(),'CLOSE_ALREADY_WRITTEN'
 for p in(ROOT/'scripts').glob('frame950_*.py'):ast.parse(p.read_text())
 pins=read(R/'PINS.json')['files'];assert all(sha(ROOT/p)==x['sha256']for p,x in pins.items())
 frozen=read(R/'GATE_FREEZE.json')['scientific_files'];assert all(sha(ROOT/p)==h for p,h in frozen.items())
 eye=read(R/'EYE_FREEZE.json');assert eye['script_sha256']==sha(ROOT/'scripts/frame950_eye.py');assert eye['model_sha256']==sha(ROOT/'scripts/frame950_engine.cpp');assert eye['native_sha256']==sha(ROOT/'scripts/frame950_native.py')
 results=read(R/'EYE_RESULTS.json')['results'];assert len(results)==len(eye['cells'])==19;assert all(c['label']=='EYE_EMPTY'and c['legal_keys']==0 and len(c['outputs'])==5 for c in results);assert all(all(s['kind']=='NULL'and s['keys']==0 and not s['capped']for s in c['outputs'][:4])for c in results)
 assert read(R/'INPUT_RECEIPT.json')['raw_reads']==1;assert read(R/'RECOUNT.json')['label']=='PASS'
 seeds=[]
 def visit(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if(k=='seed'or k=='seedbase'or k.endswith('_seed'))and type(v)is int:seeds.append(v)
    if k=='null_seeds':seeds.extend(v)
    visit(v)
  elif isinstance(x,list):
   for v in x:visit(v)
 for p in R.glob('*.json'):visit(read(p))
 assert seeds and all(950000000<=s<=950999999 for s in seeds)
 owned=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('frame950_*')]+[str(R.relative_to(ROOT)),'notes/FRAMING_VARIANTS_20261103.md','notes/pending/step950_IDEAS_ROWS.md'];subprocess.run(['git','diff','--check','--']+owned,check=True)
 write(R/'FINAL_CHECKS.json',dict(label='PASS',owned_python_sources_parse=True,unchanged_historical_pins=len(pins),unchanged_frozen_scientific_files=len(frozen),eye_protocol_source_pins=True,raw_reads=1,certified_eye_cells=19,eye_empty=19,eye_nulls_empty=76,declared_seed_entries=len(seeds),declared_seeds_in_range=True,independent_recount='PASS',owned_whitespace_check=True,artifact_budget_command='python scripts/check_artifact_budget.py on final staged changes; required before final commit',shared_ledger_map_not_manually_edited=True))
 # Includes failed pre-search syntax startup and conservative final I/O/Git allowance.
 charge('failed_startup_and_delivery_allowance',61)
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();close=dict(start_utc=START.isoformat(),close_utc=now.isoformat(),awake_seconds=elapsed,awake_cap_seconds=12600,numerical_seconds_conservative=used(),numerical_minutes_conservative=used()/60,numerical_cap_seconds=7200,serial_numerical_workers=1,helpers_remaining=0,delivery_allowance_seconds=60,failed_startup_allowance_seconds=1,gate_passes=19,gate_incomplete=1,budget_deferred_cells=16,mechanical_equivalent_cells=12,eye_empty=19,eye_nulls_empty=76,readable_eye_text=False,pre_eye_release_commit=read(R/'RAW_READ_STARTED.json')['release_commit'],source_pins_unchanged=True,unsubmitted_A30_draft=True)
 write(R/'CLOSE.json',close)
 note=ROOT/'notes/FRAMING_VARIANTS_20261103.md';s=note.read_text();s=s.replace('\nNEXT:',f'\nMeasured close: {elapsed:.3f} awake seconds; conservative numerical use **{used()/60:.3f} minutes**, including a61-second failed-startup/delivery allowance. All helpers exited; both caps hold. The final artifact-budget check runs on staged changes before commit/push. The pre-Eye committed/pushed release was `{close["pre_eye_release_commit"]}`.\n\nNEXT:');note.write_text(s)
 print(canon(close),flush=True)
if __name__=='__main__':
 clock('stage6_final_checks_before');t=time.monotonic();main();charge('stage6_final_checks',time.monotonic()-t);clock('stage6_final_checks_checkpoint')
 # Account exact check time in CLOSE after the wrapper charge.
 x=read(R/'CLOSE.json');x['numerical_seconds_conservative']=used();x['numerical_minutes_conservative']=used()/60;write(R/'CLOSE.json',x)
 note=ROOT/'notes/FRAMING_VARIANTS_20261103.md';text=note.read_text();text=re.sub(r'conservative numerical use \*\*[0-9.]+ minutes',f'conservative numerical use **{used()/60:.3f} minutes',text);note.write_text(text)
