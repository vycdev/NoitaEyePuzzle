import sys;sys.dont_write_bytecode=True
"""Final scoped hash, syntax, ownership and receipt checks; no solver calls."""
from cl1031_common import *
from cl1031_account import account
clock('closeout_final_checks_start')
compiled=[]
for p in sorted((ROOT/'scripts').glob('cl1031_*.py')):compile(p.read_text(),str(p),'exec');compiled.append(str(p.relative_to(ROOT)))
assets=read(R/'PINS1031.json')['files'];verified=0
for f in assets:assert sha(f['path'])==f['sha256'],('PIN_CHANGED',f['path']);verified+=1
for file,fields in [('PORTFOLIO_BUILD1031.json',['binary','source','model']),('CENSUS_PROTOCOL1031.json',['binary','source','menu']),('OWNER_GATE_PROTOCOL1031.json',['binary','model','source_law','physical','wrong_menu'])]:
 x=read(R/file)
 for key in fields:assert sha(x[key]['path'])==x[key]['sha256'],(file,key);verified+=1
manifest=read(R/'GENERATED_MANIFEST1031.json');inv=manifest['inventory'];assert sha(inv['path'])==inv['sha256'];files=read(inv['path'])['files'];assert len(files)==manifest['files']
for f in files:assert Path(f['path']).stat().st_size==f['bytes']and sha(f['path'])==f['sha256'],('BULK_CHANGED',f['path'])
assert sum(f['bytes']for f in files)==manifest['bytes']
c=read(R/'EYE_CENSUS1031.json');assert(c['eye_dead'],c['eye_alive'],c['null_dead'],c['null_alive'])==(1534,0,1534,0)
g=read(R/'GATE1031.json');assert g['status']=='PASS'and g['positive_passes']==3 and g['negative_passes']==12
assert sum(x['exact']for x in g['grades']if x['kind']=='positive')==3
assert read(R/'EYE_RUN1031.json')['calls']==0 and read(R/'EYE_RUN1031.json')['keys']==0
assert read(R/'RECOUNT1031.json')['primary_calls']==3180
assert read(R/'GATE_SOURCE_USAGE1031.json')['used_ids']==[56400,56401,56402,56403]
changed=subprocess.check_output(['git','diff','--name-only'],text=True).splitlines()+subprocess.check_output(['git','ls-files','--others','--exclude-standard'],text=True).splitlines()
def owned(p):return p.startswith('scripts/cl1031_')or p.startswith('results/cl_ladder_1031_20261104/')or p in['notes/CL_PORTFOLIO_LADDER_20261104.md','notes/pending/step1031_IDEAS_ROWS.md']
assert all(owned(p)for p in changed),('UNOWNED_WORKTREE_CHANGE',[p for p in changed if not owned(p)])
acct=account('final_checks');assert acct['conservatively_charged_machine_minutes']<238
write(R/'FINAL_CHECKS1031.json',dict(status='PASS',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),python_syntax_files=len(compiled),preserved_and_frozen_pins_verified=verified,generated_files_verified=len(files),generated_bytes_verified=manifest['bytes'],all_uncommitted_paths_owned=True,owner_gate='3/4 exact and12/12zero-output',fitted_eye_calls=0,primary_calls=3180,helpers_remaining=0,helper_evidence='All numerical subprocesses are synchronous, every two-worker pool has joined, all stage controllers completed; no unrelated-process inspection.',corrections='Report-draft quoting and whitespace were caught by in-memory syntax/diff checks and fixed before report execution; no scientific solver or policy was retuned.',conservative_machine_minutes=acct['conservatively_charged_machine_minutes']))
clock('closeout_final_checks_complete',generated_files=len(files),pins=verified)
