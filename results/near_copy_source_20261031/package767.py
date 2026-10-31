print('767_PACKAGE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common767 import *
def run():
 clock('package_before',delivery=True)
 from decision767 import seal,state,finalizer,renderer
 immutable=['SOURCE_AUDIT.json','CLOSURE_SCREEN.json','FRONTIER_TABLES.json','POWER.json','EYE_RECOUNT.json']
 before={n:sha(P/n)for n in immutable};r=load(P/'REPAIRS.json')
 if not r['formatting']:
  r['formatting'].append(dict(number=1,event='Final Markdown QA supplies spaces between ordinary words and numeric counts, retaining literal machine/setting identifiers',measurement_hashes_unchanged=before));save('REPAIRS.json',r)
  s=load(P/'CONTROL_LEDGER.json');s['repairs']=r;seal(s)
  v=load(P/'VALIDATION.json');v['repair_counts']={k:len(a)for k,a in r.items()};v['formatting_only_closeout']='REPAIRS.json';save('VALIDATION.json',v)
 cells=[d['id']+'__'+m for d in load(P/'SETTINGS.json')['settings']for m in('K0','R_6_3')];v=finalizer({},cells);save('FINAL_LABEL.json',v);(P/'FINAL_LABEL.txt').write_text(renderer(v));save('FINAL_LABEL.json',finalizer({},cells),G/'control_empty_rebuild');assert canon(load(G/'control_empty_rebuild/FINAL_LABEL.json'))==canon(v)
 rr=load(P/'ALL_VERDICT_TABLES_REBUILD.json')
 for entry in rr['control_tables']:
  if entry['table']=='FINAL_LABEL.json':entry['sha256']=sha(G/'control_empty_rebuild/FINAL_LABEL.json')
 rr['final_control_hash']=v['control_hash'];save('ALL_VERDICT_TABLES_REBUILD.json',rr)
 from deliver767 import run as report
 report();assert before=={n:sha(P/n)for n in immutable}
 save('ENVIRONMENT_DEVIATIONS.json',dict(status='DISCLOSED',scientific_interpreters='absolute Python -I -S -B through unchanged754 plus adapted762 native supervisor; Node single-threaded/V8 pool1 and uncaught-exception handler',native_helpers='clang++ tool-owned synchronous native builds completed under3 seconds; no Python faulthandler or separate90s startup guard for compiler commands',own_signal='One TERM to own watchdog-recorded child denied by OS; only tool-owned Ctrl-C later used for slow validation. No other process inspected or targeted.',git='Direct commands in tool TTY, pack.threads1/index.threads1 and maintenance.auto=false/gc.auto=0 per command. Artifact checker uses captured Git metadata pipes with the same command-local config environment.',scientific_changes_after_final_source_freeze=False,permitted_value_preserving_changes=['baseline success/index/w metadata adapters','empty-intersection pruning in independent report-only closure recount','new validation-only entry command','identical duplicate control-registry removal','Markdown spacing'],no_shared_files_edited=True))
 reproduce='''# Reproduce step 767

All commands run from this clone. The executable and generated outputs are ignored. No raw Eye data is needed or permitted. Prerequisites are the unchanged hash-pinned public757 closure/vendor and public-book files listed in INPUT_PINS.json, plus Python3.12/NumPy/SciPy, Node and clang++. The source books are public; no private fixture or answer artifact is used.

Build the unchanged detector/algebra and759 codec/null library plus the owned geometry sidecar:

```sh
mkdir -p results/near_copy_source_20261031/generated/tmp results/near_copy_source_20261031/generated/cache
TMPDIR="$PWD/results/near_copy_source_20261031/generated/tmp" clang++ -O3 -shared -fPIC -std=c++17 results/flat_arm_redteam_20261030/core751.cpp -o results/near_copy_source_20261031/generated/core751.dylib
TMPDIR="$PWD/results/near_copy_source_20261031/generated/tmp" clang++ -O3 -shared -fPIC -std=c++17 results/map_corner_redteam_20261031/core759.cpp -o results/near_copy_source_20261031/generated/core759.dylib
TMPDIR="$PWD/results/near_copy_source_20261031/generated/tmp" clang++ -O3 -shared -fPIC -std=c++17 results/near_copy_source_20261031/count767.cpp -o results/near_copy_source_20261031/generated/count767.dylib
sed 's@near_copy_source_20261031/study767.py@near_copy_source_20261031/finish767.py@g' results/near_copy_source_20261031/watch767.cpp > results/near_copy_source_20261031/generated/watch_finish767.cpp
TMPDIR="$PWD/results/near_copy_source_20261031/generated/tmp" clang++ -O2 -std=c++17 results/near_copy_source_20261031/generated/watch_finish767.cpp -o results/near_copy_source_20261031/generated/watch_finish767
results/near_copy_source_20261031/generated/watch_finish767 replay
```

The native supervisor launches `/Users/vycdev/eyeloop/venv/bin/python -I -S -B` through unchanged `results/key_selected_return_20261031/boot754.py`, over pipes from a non-login shell. Replay has a600-second local cap, reconstructs160 balanced source objects and128 complete packet/row objects from committed hash targets, and writes OBJECT_REPLAY.json. No ignored historical packet file is required for this replay. The public dependencies must match INPUT_PINS.json.

The recorded original pipeline commands were `generated/watch767 stage0`, `stage1`, `stage2`, `stage3`, `stage4`, `validate`, then `generated/watch_finish767 rebuild`, `report`, `replay`, `package`, `budget` and `budget_final`, all under this results directory. Stage0 is the development/control history; two allowed logic repairs retire the first source/cipher cohorts. The final experimental trial bases are767210000 (source audit),767220000 (closure screen),767230000 (frontier). The nine-book rotation is `base + (-base)%9 + index*9 + ((index//2)%3 if even else3+(index//2)%6)`. Source RNG has domain767000000 and law/trial tags. No pilot or main draw occurred. The research launcher retains the original fixed four-hour authorization clock; it is intentionally not a general future research launcher.

`ALL_VERDICT_TABLES_REBUILD.json` records full empty-directory canonical rebuilds. `GENERATED_MANIFEST.json` authenticates immutable scientific bulk, including retired attempts and rebuild inputs/outputs. Transient logs, PIDs, temporary/cache files and native executables are excluded from that scientific-data manifest. All new writes are confined to this repository.
'''
 (P/'REPRODUCE.md').write_text(reproduce)
 files=[];dirs=['source_audit','closure_screen','frontier','source_audit_no_value1','retired_logic1','retired_logic2','frontier_schema_bookkeeping','frontier_schema_bookkeeping2','empty_rebuild','empty_rebuild_slow_prefix','empty_rebuild_pin_prefix','control_empty_rebuild','control_empty_rebuild_duplicate_prefix']
 for name in dirs:
  folder=G/name
  if not folder.exists():continue
  for f in sorted(folder.rglob('*')):
   if f.is_file():files.append(dict(path=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=sha(f)))
 for name in('pipeline_packets.json','saved_descriptive_rows.jsonl','saved_restarts.json','duplicate_control_registry_before.json'):
  f=G/name
  if f.exists():files.append(dict(path=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=sha(f)))
 save('GENERATED_MANIFEST.json',dict(status='PASS',scope='immutable task-owned scientific bulk only; excludes transient logs, native executables, tmp/cache and mutable delivery snapshots',files=files,total_bytes=sum(x['bytes']for x in files),regeneration='REPRODUCE.md; OBJECT_REPLAY_TARGETS.json; exact source/key/counter pins in INPUT_PINS.json and PRE_COHORT_SEAL.json',python='/Users/vycdev/eyeloop/venv/bin/python',bootstrap='results/key_selected_return_20261031/boot754.py',numpy=np.__version__,scipy=__import__('scipy').__version__,workers='one serial numerical worker; synchronous single-threaded Node child'))
 code=[f for f in sorted(P.iterdir())if f.is_file()and f.suffix in('.py','.cjs','.cpp')]
 save('FINAL_CODE_PINS.json',dict(status='PASS',files=[dict(path=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=sha(f))for f in code],settings_sha256=sha(P/'SETTINGS.json'),protocol_sha256=sha(P/'PROTOCOL.json')))
 save('DELIVERY_CHECKS.json',dict(status='PASS',readable_recovered_text=False,source_audit='PASS',closure_screen='PASS',frontier='NO_ELIGIBLE_ARM',primary='NOT_RUN',independent_validation=load(P/'VALIDATION.json')['status'],all_verdict_tables_rebuilt=load(P/'ALL_VERDICT_TABLES_REBUILD.json')['status'],source_and_packet_object_replay='OBJECT_REPLAY.json',startup_stalls=load(P/'STARTUP_STALLS.json')['count'],repairs={k:len(a)for k,a in r.items()},measurement_hashes_unchanged=before,clock=clock('package_checkpoint',delivery=True)))
