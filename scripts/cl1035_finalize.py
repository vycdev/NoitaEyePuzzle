import sys;sys.dont_write_bytecode=True
from cl1035_common import *
clock('closeout_final_verification')
python_files=list((ROOT/'scripts').glob('cl1035_*.py'))
for p in python_files:compile(p.read_text(),str(p),'exec')
for p in R.glob('*.json'):read(p)
build=read(R/'REPAIR_BUILD1035.json');protocol=read(R/'LADDER_PROTOCOL1035.json')
assert sha(ROOT/'scripts/cl1035_portfolio.cpp')==build['source']['sha256']
assert sha(G/'portfolio')==build['binary']['sha256']==protocol['binary']['sha256']
cp=read(R/'CENSUS_PROTOCOL1035.json');assert sha(G/'root_engine')==cp['binary']['sha256']
for x in cp['menus']:assert sha(x['menu']['path'])==x['menu']['sha256']
f=read(R/'RESERVATIONS1035.json');assert sha(f['inventory']['path'])==f['inventory']['sha256']
assert read(R/'RECOUNT1035.json')['status']=='PASS'
assert read(R/'GATE1035.json')['owner_gate_calls']==0 and read(R/'EYE_RUN1035.json')['eye_fitted_calls']==0
assert read(R/'SCOPE_AUDIT1035.json')['excluded_committed_metadata_files_read_and_hashed']==15
files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='GENERATED_FILES1035.json'and not any(x in p.parts for x in ['tmp','cache'])]
write(G/'GENERATED_FILES1035.json',files);write(R/'GENERATED_MANIFEST1035.json',dict(full_manifest=pin(G/'GENERATED_FILES1035.json'),count=len(files),bytes=sum(x['bytes']for x in files),regeneration='REPRODUCE1035.md;frozen input/output hashes;initial prechecks preserved',active_numerical_helpers=0))
write(R/'FINAL_CHECKS1035.json',dict(status='PASS_REPLAY_WITH_RECORDED_SCOPE_VIOLATION',python_entrypoints=len(python_files),native_solver_source_and_binary_unchanged_since_seal=True,census_and_all_three_menu_pins=True,source_inventory_preserved=True,all_primary_calls_recounted=True,all_emitted_witnesses_independently_reencrypted=True,scope_violation=pin(R/'SCOPE_AUDIT1035.json'),generated_files=len(files),generated_bytes=sum(x['bytes']for x in files),research_map_not_run=True,active_numerical_helpers=0))
now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()/60
write(R/'FINAL_ACCOUNTING1035.json',dict(start_utc=START.isoformat(),utc=now.isoformat(),awake_minutes=elapsed,conservatively_charged_machine_minutes=2*elapsed,extra_final_git_reserve_machine_minutes=4,total_charge_with_final_git_reserve=2*elapsed+4,machine_limit=280,awake_limit_minutes=240,rule='twice all elapsed wall time including source audit,waits,reasoning,numerical overlap,verification;additional4machine minutes for final Git',active_numerical_helpers=0))
assert 2*elapsed+4<280
print(json.dumps(dict(status='FINAL_VERIFIED_WITH_SCOPE_EXCEPTION',python_files=len(python_files),generated_files=len(files),generated_bytes=sum(x['bytes']for x in files),machine_charge_with_reserve=2*elapsed+4)),flush=True)
