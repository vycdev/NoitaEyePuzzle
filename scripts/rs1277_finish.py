"""Compact RESYNC1277 closeout; no new research experiment."""
from rs1277_common import *

def run():
 clock('stage5_validation_before')
 assert read(R/'STAGE0.json')['passed'] and read(R/'VERIFICATION.json')['passed']
 assert read(R/'STAGE1.json')['status']=='SPECIFIED_STATELESS_PRIOR_EXCLUDED'
 assert len(read(R/'WINDOW_PROBABILITIES.json')['rows'])==18
 assert len(read(R/'STAGE0.json')['roundtrips'])==15
 examples=read(R/'KNOWN_ALGEBRA.json')
 assert examples['global_power_example']['synthetic_copy_roundtrips']==4
 assert examples['local_counterexample']['synthetic_copy_roundtrips']==4
 code=list((ROOT/'scripts').glob('rs1277_*.py'))
 for p in code:compile(p.read_text(),str(p),'exec')
 for p in R.glob('*.json'):read(p)
 # Verify documentation links without touching the linked input contents.
 docs=[ROOT/'notes/RESYNC_20261110.md',ROOT/'notes/pending/step1277_IDEAS_ROWS.md',R/'REPRODUCE.md']
 for p in docs:
  for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):assert (p.parent/target).exists(),(p,target)
 assert len((ROOT/'notes/RESYNC_20261110.md').read_text().split())<850
 facts=(ROOT/'notes/EYE_FACTS.md').read_text();assert facts.count('\n45. ')==1 and facts.count('- **RESYNC1277:**')==1
 previous=subprocess.check_output(['git','show','1b84119657aa038efcb08c21485ec3953b0651c5:notes/EYE_FACTS.md'],text=True,timeout=30)
 stripped=re.sub(r'\n45\. .*?\n\n(?=## Constraints)', '\n', facts,flags=re.S)
 stripped=re.sub(r'\n- \*\*RESYNC1277:\*\*[^\n]+\n','',stripped)
 assert stripped==previous,'PRESERVE_ALL_HISTORICAL_FACT_BYTES'
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 dump('MANIFEST',dict(generated=manifest,code=[pin(p) for p in sorted(code)],public_input=pin(ROOT/'data/derived/messages.json'),python=sys.version,dependencies='Python standard library only',reproduction='results/resync_1277_20261110/REPRODUCE.md',native_or_detached_workers=0,helpers_remaining=0))
 x=clock('stage5_checkpoint',facts_added=[45],constraints_added=1,shape_pilot='NOT_RUN_STAGE1_EARLY_STOP')
 clocks=[json.loads(s) for s in (R/'CLOCK.jsonl').read_text().splitlines()]
 dump('CLOSEOUT',dict(status='COMPLETE_STAGE1_EARLY_ANSWER',start_utc=START.isoformat(),research_and_documentation_end_utc=x['utc'],charged_awake_seconds=x['charged_awake_seconds'],limit_seconds=7200,min_recorded_free_bytes=min(v['free_bytes'] for v in clocks),no_eye_key_fit_or_decoder=True,no_readable_eye_text=True,shape_pilot='NOT_RUN',shape_main='NOT_RUN',workers=1,all_helpers_stopped=True,owner_gate='unchanged',shared_lane1_ledgers='unchanged',fact=45,next='Freeze an occurrence-conditioned stateless prior and power-test full-tail shapes against L1249/W8.'))
if __name__=='__main__':run()
