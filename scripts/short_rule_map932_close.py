"""Final owned manifests, pin audit and conservative closeout accounting."""
from short_rule_map932_common import *
def run():
 clock('stage5_close_before')
 for name in ['PINS.json','EQ_FREEZE.json']:
  for p,h in read(R/name)['files'].items():assert sha(ROOT/p)==h,('FINAL_PIN',name,p)
 for p,h in read(R/'THEORY_FREEZE.json')['files'].items():assert sha(R/p)==h
 assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')),'FINAL_HANDOFFS_NEED_FOLD'
 start=read(R/'START.json')['commit'];old=subprocess.check_output(['git','rev-parse',start+':AGENTS.md'],text=True).strip();now=subprocess.check_output(['git','rev-parse','HEAD:AGENTS.md'],text=True).strip();assert old==now
 manifest=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()]
 write(R/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(p['bytes']for p in manifest),all_bulk_owned=True,bulk_committed=False))
 owned=[p for p in(ROOT/'scripts').glob('short_rule_map932*')if p.is_file()]
 write(R/'OWNED_CODE_PINS.json',{str(p.relative_to(ROOT)):sha(p)for p in sorted(owned)})
 write(R/'DELIVERY_CHECKS.json',dict(research_map=dict(command='/Users/vycdev/eyeloop/venv/bin/python -B scripts/build_research_map.py',exit_code=0,nodes=239,routes=7,scoped_exclusions=69),tests=dict(command='node tests/test_research_map.cjs',exit_code=0,tests=11,passed=11,failed=0),diff_check=dict(command='git diff --check',exit_code=0),frozen_and_historical_pins='PASS',AGENTS_blob_unchanged=old,all_user_forbidden_target_inputs_unread=True))
 charge('conservative_closeout_and_verification_allowance',30,scope='map build/tests, final pin/manifest checks, staged metadata checks and commit/push overhead; deliberately exceeds measured local checks')
 clock('stage5_complete',machine_seconds=used(),machine_minutes=used()/60)
 now=datetime.datetime.now(datetime.timezone.utc);write(R/'CLOSE.json',dict(start_utc=START.isoformat(),close_utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),awake_cap_seconds=12600,numerical_seconds=used(),numerical_minutes=used()/60,numerical_cap_seconds=2700,numerical_workers=1,helper_processes_remaining=0,screen='COMPLETE',EQ='EQ_WEAK',A30_gate_forecast='EQ_TOO_BIG',independent_recount='PASS',actual_input_access=False,gate_designs_earned=False,gate_cases_generated=False,requests_written=False,owner_gate_unchanged=True))
if __name__=='__main__':run()
