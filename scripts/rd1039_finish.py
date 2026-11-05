from rd1039_common import *
clock('closeout_verification_before')
assert read(R/'RECOUNT1039.json')['status']=='PASS'
assert read(R/'REPRODUCE1039.json')['status']=='PASS'
assert read(R/'FRESHNESS_FINAL1039.json')['status']=='PASS_RESERVED_UNPLANTED'
assert read(R/'CENSUS1039.json')['eye_entries_called']==0
assert not (R/'EYE_ACCESS1039.json').exists()
assert not (R/'CENSUS_PROTOCOL1039.json').exists()
for p in (ROOT/'scripts').glob('rd1039_*.py'):
    ast.parse(p.read_text(),filename=str(p))
owned=lambda p: p.startswith('scripts/rd1039_') or p.startswith('results/root_domain_1039_20261105/') or p in ['notes/ROOT_DOMAIN_EYE_20261105.md','notes/pending/step1039_IDEAS_ROWS.md']
changed=subprocess.check_output(['git','diff','--name-only'],text=True).splitlines()
untracked=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],text=True).splitlines()
assert all(owned(p) for p in changed+untracked),(changed,untracked)
assert subprocess.run(['git','check-ignore','-q',str(G/'inputs/pilot0_plant.json')]).returncode==0
files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
write(R/'GENERATED_MANIFEST1039.json',dict(status='SEALED',files=files,count=len(files),bytes=sum(p['bytes'] for p in files),
      regeneration='Use a NEW task-owned output tree: rd1039_stage0.py;rd1039_controls.py;rd1039_price.py;rd1039_pilot.py freeze;rd1039_pilot.py run;rd1039_decisions.py;rd1039_recount.py;rd1039_reproduce.py;rd1039_finalfreshness.py. Never overwrite this run. Public source seeds/hashes and exact commands are in the protocols/scripts. Native timing fields may differ; source/key/null seed replays are exact.',
      dependencies='Python3.12standardlibrary;clang++AppleC++;no package install. Compiler invocations use-O3-std=c++17;null library additionally-dynamiclib. Threadenv1. Native binaries and all temp/cache writes are task-local.',
      no_later_generated_writes='The final checkpoint prints its commit rather than appending to the now-sealed generated checkpoint journal.'))
for p in files:assert sha(p['path'])==p['sha256'] and Path(p['path']).stat().st_size==p['bytes']
elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
write(R/'DELIVERY1039.json',dict(status='COMPLETE_STOP_RULE_HONORED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),
      start_utc=START.isoformat(),awake_minutes=elapsed/60,conservatively_charged_machine_minutes=elapsed/60+2,
      final_git_allowance_minutes=2,limit_awake_minutes=240,limit_machine_minutes=280,
      workers='At most1numericalchild;serialcontroller;maximum2totalprocesses during numerical work. All own helpers exited.',
      primary_calls=17,primary_packets=438,recount=pin(R/'RECOUNT1039.json'),generated=pin(R/'GENERATED_MANIFEST1039.json'),
      stage_checkpoints=[json.loads(s) for s in (G/'CHECKPOINTS1039.jsonl').read_text().splitlines()],
      python_ast='PASS',owned_path_check='PASS',eye_payload_read_or_hashed=False,gate_plants_generated=0,
      readable_eye_text=False,SIGNAL=False,stop_reason='Pilot0/4requirednarrowdeaths;10/32nulls>25percentLOW_POWER.',
      note='Final commit hash is printed by the final checkpoint and reported to the user;it cannot be embedded in its own commit.'))
assert elapsed/60+2<280 and elapsed/60<240
with (ROOT/'notes/ROOT_DOMAIN_EYE_20261105.md').open('a') as f:
    f.write(f'\nFinal verification: **{elapsed/60:.3f} awake minutes**, **{elapsed/60+2:.3f} conservatively charged machine minutes** including a two-minute final Git allowance. All **{len(files)} generated files / {sum(p["bytes"] for p in files):,} bytes** are hash/size sealed. Python syntax and owned-path checks pass; the final staged artifact-budget check and push follow.\n')
clock('closeout_verification_complete',generated_files=len(files),generated_bytes=sum(p['bytes'] for p in files),awake_minutes=elapsed/60)
