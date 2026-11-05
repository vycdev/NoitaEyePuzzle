"""Finalize owned manifests and required checks, then publish lane1 closeout."""
import sys;sys.dont_write_bytecode=True
from m81_1054_common import *
clock('stage5_final_checks_start')
inherited={}
for filename in ['calls.jsonl','independent_calls.jsonl']:
    for line in (G/filename).read_text().splitlines():
        row=json.loads(line)
        for field in ['input','output','primary_output']:
            p=row.get(field)
            if isinstance(p,dict) and 'path' in p:inherited[p['path']]=p
eye=read(R/'EYE1054.json');inherited[eye['packet']['path']]=eye['packet']
manifest=[]
for p in sorted(G.rglob('*')):
    if not p.is_file() or p==G/'MANIFEST1054.json':continue
    rel=str(p.relative_to(ROOT))
    # Native Eye call inputs and actual parent bytes were authenticated in Stage4.
    if rel in inherited:
        row=dict(inherited[rel]);assert p.stat().st_size==row['bytes'];row['hash_origin']='INHERITED_CREATION_OR_STAGE4_RECEIPT'
    else:
        row=pin(p);row['hash_origin']='CLOSEOUT_SYNTHETIC_OR_METADATA_HASH'
    manifest.append(row)
write(G/'MANIFEST1054.json',dict(files=manifest))
write(R/'GENERATED_MANIFEST1054.json',dict(files=len(manifest),bytes=sum(x['bytes'] for x in manifest),manifest=pin(G/'MANIFEST1054.json'),dependencies=dict(python=sys.version,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],packages='Python standard library only; compiled serial C++17 and one task-local dylib'),seeds='1054xxxxxx; exact formulas in PROPOSALS/PILOT_FREEZE/GATE_FREEZE/EYE_FREEZE',synthetic_regeneration_command=f'{PY} -B scripts/m81_1054_reproduce.py --sources',native_compile_commands=['clang++ -O3 -std=c++17 scripts/m81_1054_engine.cpp -o results/marathon81_1054_20261105/generated/engine','clang++ -O3 -std=c++17 scripts/m81_1054_independent.cpp -o results/marathon81_1054_20261105/generated/independent','clang++ -O3 -std=c++17 -dynamiclib scripts/cl1030_null_kernel.cpp scripts/cl1030_null_detect.cpp -o results/marathon81_1054_20261105/generated/null947.dylib'],regeneration_scope='Synthetic packet bytes and answer provenance reproduce from public source hashes and frozen seeds; reproduction writes new files under generated/reproduction, never overwrites scientific originals. Native semantic key sets are deterministic; timing/clock fields and binary bytes are platform dependent. Consumed Eye authorizations must not be rerun.',eye_parent_and_native_input_hashes='Inherited Stage4/creation receipts; no parent or native Eye call input reopened during closeout. Redundant synthetic null JSON serialization hashes are artifact bookkeeping, not actual-input research.'))
owned_py=sorted((ROOT/'scripts').glob('m81_1054_*.py'))
for p in owned_py:ast.parse(p.read_text(),filename=str(p))
preserved=[]
for p in read(R/'SCREEN_BUILD1054.json')['sources']:
    assert sha(ROOT/p['path'])==p['sha256'];preserved.append(p)
for field,path in [('model',ROOT/'scripts/m81_1054_model.py'),('solver',ROOT/'scripts/m81_1054_engine.cpp'),('binary',G/'engine'),('null',ROOT/'scripts/m81_1054_nulls.py'),('grader',ROOT/'scripts/m81_1054_pilot.py')]:assert sha(path)==read(R/'GATE_FREEZE1054.json')[field]['sha256']
for field,path in [('controller',ROOT/'scripts/m81_1054_eye.py'),('solver',G/'engine'),('checker',G/'independent')]:assert sha(path)==read(R/'EYE_FREEZE1054.json')[field]['sha256']
ag=next(p for p in read(R/'PINS1054.json')['files_read'] if p['path']=='AGENTS.md');assert sha(ROOT/'AGENTS.md')==ag['sha256']
subprocess.run([PY,'scripts/build_research_map.py'],check=True)
subprocess.run(['node','tests/test_research_map.cjs'],check=True)
subprocess.run(['git','diff','--check'],check=True)
write(R/'FINAL_CHECKS1054.json',dict(status='PASS',python_ast_files=len(owned_py),map_build='PASS',map_tests='PASS',whitespace='PASS',preserved_scientific_sources=preserved,gate_and_eye_pins='UNCHANGED',AGENTS='UNCHANGED',numerical_helpers='All serial subprocess.run children collected; no own numerical worker remains',eyes_researched_only_in_frozen_stage4=True,folded=[x['path'] for x in read(R/'LEDGER_FOLD1054.json')['folds']]))
commits=subprocess.check_output(['git','log','--format=%H %s','--grep=Step1054 Marathon81','--max-count=30'],text=True).splitlines();write(R/'COMMITS1054.json',dict(checkpoints_before_final_closeout=commits,final_commit='Recorded by final git commit/push, cannot self-reference without changing its hash.'))
now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
write(R/'CLOSEOUT1054.json',dict(start_utc=START.isoformat(),snapshot_utc=now.isoformat(),awake_minutes=elapsed/60,conservative_machine_minutes_including_final_git_allowance=elapsed/60+3,limits=dict(awake=210,machine=190,closeout=20),final_git_allowance_minutes=3,stage5_minutes=(now-dt.datetime.fromisoformat(next(json.loads(s)['utc'] for s in (R/'CLOCK1054.jsonl').read_text().splitlines() if json.loads(s)['stage']=='stage5_recount_start'))).total_seconds()/60,workers=1,threads=1,subagents=0,readable_eye_text=False,proposals=12,new=8,duplicates=4,kept=2,pilots='QROW4/4 exact;TRIROW4/4 exact',gates='QROW4/4 owner (2exact);TRIROW4/4 owner (3exact)',eye='Two frozen complete domains empty;8matched nulls empty; all independent censuses agree',pending_at_snapshot=[str(p.relative_to(ROOT)) for p in (ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')]))
clock('stage5_complete')
checkpoint('closeout ledger folds, independent recount, map and artifact checks',shared=True)
