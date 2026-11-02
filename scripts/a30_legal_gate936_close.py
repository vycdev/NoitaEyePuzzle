"""Owned final clocks, source/bulk manifests and preservation checks."""
from a30_legal_gate936_common import *
def close():
 clock('close_before');t=time.monotonic()
 for p,h in read(R/'PINS.json')['files'].items():assert sha(ROOT/p)==h,('PIN',p)
 for rule in read(R/'PACKAGES.json')['ready_rules']:
  for p,h in read(R/f'PACKAGE_FREEZE_{rule}.json')['files'].items():assert sha(ROOT/p)==h,('PACKAGE',rule,p)
 assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')),'UNFOLDED_PENDING_AT_COMMIT'
 paths=[p for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST.json',dict(files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in paths],total_bytes=sum(p.stat().st_size for p in paths),bulk_committed=False,synthetic_and_public_only=True))
 # Includes every tiny parsing/check/script-edit command and standard Git/map/check
 # overhead; deliberately larger than their measured process durations.
 if not any(json.loads(line)['stage']=='conservative_delivery_allowance'for line in(R/'MACHINE.jsonl').read_text().splitlines()):charge('conservative_delivery_allowance',60,scope='all tiny metadata/compilation-parse checks, implementation helper executions, map/tests/artifact check/Git overhead')
 charge('final_manifest_and_pins',time.monotonic()-t);now=datetime.datetime.now(datetime.timezone.utc);write(R/'CLOSE.json',dict(start_utc=START.isoformat(),close_utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),awake_cap_seconds=12600,numerical_seconds=used(),numerical_minutes=used()/60,numerical_cap_seconds=5400,numerical_workers=1,helper_processes_remaining=0,labels=read(R/'PILOT.json')['labels'],owner_gate_credit=False,full_gate_cases_generated=False,request_drafts=read(R/'PACKAGES.json')['request_drafts'],requests_submitted=False,eye_inputs_read_or_hashed=False,private_fixture_touched=False,AGENTS_changed=False));clock('close_checkpoint',numerical_minutes=used()/60)
if __name__=='__main__':close()
