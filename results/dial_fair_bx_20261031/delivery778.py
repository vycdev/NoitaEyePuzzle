print('778_DELIVERY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,os,json,hashlib,datetime,runpy,subprocess
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';sys.path.insert(0,str(D))
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
for i,(k,v)in enumerate([('pack.threads','1'),('index.threads','1'),('maintenance.auto','false'),('gc.auto','0')]):os.environ[f'GIT_CONFIG_KEY_{i}']=k;os.environ[f'GIT_CONFIG_VALUE_{i}']=v
os.environ['GIT_CONFIG_COUNT']='4'
def read(p):return json.loads(pathlib.Path(p).read_text())
def canon(z):return json.dumps(z,sort_keys=True,separators=(',',':'),allow_nan=False)
def save(n,z):(D/n).write_text(json.dumps(z,sort_keys=True,indent=2)+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  while b:=f.read(1024*1024):h.update(b)
 return h.hexdigest()
def audit():
 from base778 import state
 validations=[read(D/f'VALIDATION_PART{k}.json')for k in range(2)];assert all(v['all_pass']for v in validations)
 tables=read(D/'MAIN_TABLES.json');expected_corners=sum(g['events']['CMm5']['count']for a,g in tables['groups'].items()if a.endswith('/all'));checked_corners=sum(r['CMm5']for v in validations for r in v['recount']);assert checked_corners==expected_corners
 assert read(D/'EMPTY_REBUILD.json')['all_equal']and read(D/'POWER_REBUILD.json')['all_equal']
 assert read(D/'SAVED_VERDICT_REBUILD.json')['all_equal']
 assert read(D/'REBUILD.json')['label']==read(D/'FINAL_LABEL.json')['rebuild']
 assert all(read(D/f'NO_VALUE_FIX2_PART{k}.json')['all_completed_values_identical']for k in range(2))
 sources=[p['totals']for p in validations];pins=read(D/'PINS.json');pinchanges=[n for n,r in pins.items()if sha(ROOT/n)!=r['sha256']];assert not pinchanges,pinchanges
 stalls=list()
 if(D/'STARTUP_STALLS.jsonl').exists():stalls=[json.loads(line)for line in(D/'STARTUP_STALLS.jsonl').read_text().splitlines()]
 save('STARTUP_STALLS.json',dict(count=len(stalls),rows=stalls,zero_is_a_startup_event_count_not_a_corner_rate=True))
 clock=[json.loads(line)for line in(D/'CLOCK.jsonl').read_text().splitlines()];state=state();assert state['no_value_repairs']==len(state.get('postcohort_no_value',[]));assert state['logic_repairs']==len(state.get('postcohort_logic',[]));assert state['formatting_repairs']==len(state.get('postcohort_formatting',[]))
 save('FINAL_CONTROL_AUDIT.json',dict(measured_state=state,actual_counts=read(D/'COHORT_COUNTS.json'),original_pins_unchanged=True,validation=sources,repair_counts_asserted_against_serialized_events=True,all_primary_row_counts_asserted_first=True,all_corner_independent_recounts=True,corner_count=checked_corners,replay_trials=sum(len(v['replay_trials'])for v in validations),label=read(D/'FINAL_LABEL.json'),startup_stalls=len(stalls)))
 save('EXECUTION_AUDIT.json',dict(start='2026-10-31T16:35:56+00:00',now=datetime.datetime.now(datetime.timezone.utc).isoformat(),deadline='2026-10-31T20:35:56+00:00',worker_launch='2026-10-31T16:40:04+00:00',worker_launch_after_setup_seconds=248,workers=2,outer_startup_digest_cpu_seconds=1.05,clock_rows=len(clock),clock_file='CLOCK.jsonl',stage_checkpoints=[v for v in clock if v.get('stage')in ['stage0_saved_finish','stage1_arithmetic','stage2','science_frozen','stage3_pilot','stage3_power','stage4_complete','validation_part0','validation_part1','validation_rebuild']],repairs=state,startup_stalls=len(stalls),partial_constructor_key_proofs=[read(D/f'NO_VALUE_FIX2_PART{k}.json')for k in range(2)],ordering_qualifications=['Independent detector/graph/encoder/BACK additions drafted before775 code; complete closure traversal written after775 control preflight exposure.','Additional committed prefix-tree receipt opened during initial definition discovery; no raw Eye bodies and no new runtime input values.','Repeated control-ledger collision happened before fresh cohort and was replayed serially.','OWNER_COMPARISON and exact overlap/766 supplements are late descriptive checks, zero additional decision weight.'],first_cohort_utc=min(v['utc']for v in clock if v.get('stage')=='pilot_before'),frozen_before_first_cohort=read(D/'SCIENCE_FREEZE.json')['utc'],power_remained_binding=True))
 return dict(all_pass=True,startup_stalls=len(stalls))
def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file()or p.is_symlink()or any(x in p.parts for x in ['tmp','cache']):continue
  if p.suffix in ['.log','.cpu','.pid']or p.name.endswith('.watch.json'):continue
  files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes']for x in files),excluded='Volatile launch/CPU/watch logs and caches; historical775 bulk streamed read-only, never copied.'))
 (D/'REPRODUCE.md').write_text('Apple Silicon macOS; Python3.12/numpy/scipy; clang++17; Node. No install or public fetch was needed. All task caches/temp/bulk are generated/.\n\nUse absolute /Users/vycdev/eyeloop/venv/bin/python-I-S-B through unedited results/key_selected_return_20261031/boot754.py, first marker/faulthandler, from non-login pipes. setup778.py builds the own watchdog/independent detector; launch778.py starts two worker778.py jobs. Dispatch only through generated/JOB{0,1}.json via atomic rename. Exact original job payloads and per-stage timings are hashed in GENERATED_MANIFEST; scripts/ref pins in PINS and SCIENCE_FREEZE. Fresh namespaces: source audits778020000+, power778031000+n, pilot778100000+, main778200000+.\n\nReproduction order: saved778.saved slots0/1; pre778.preflight; geometry778.run; saved778.finish; describe778.stage2; power778.run; pre778.ready; cohort778.cohort pilot slots(n256,small256,fence0,null64); runtime778.check slots then finish; cohort778.main slots; cohort778.reports slots; owner778.run; finalize778.final; validate778.audit slots; extra778.power_rebuild/giants/old766; finalize778.rebuild; report778.render. The initial optional F4 plan cache is now isolated by base778; reset778 is a historical pre-cohort repair driver and need not be repeated. Disable the Python heartbeat alarm before Node exec, as in current keyexec778. Runtime binding/check and no-value repair receipts preserve the original run’s corrections and exact unchanged-value proofs. Never overwrite a prior generated cohort; reproduce in another task-local generated directory with its own runtime adapter.\n\nDelivery: stop both owned workers through stop jobs, then run delivery778 audit/manifest and checks through watch778. Every Git subprocess inherits per-command pack/index threads1 and automatic maintenance/gc off; direct Git uses the same-c flags andTTY. Stage only compact result scripts/receipts, the requested note, ledger and generated research-map files.\n')
 with(D/'REPRODUCE.md').open('a')as f:f.write('''
Exact initial commands from repository root (use a fresh output directory and a new START timestamp for a later replay, preserving every scientific seed/setting):

```sh
mkdir -p results/dial_fair_bx_20261031/generated/tmp results/dial_fair_bx_20261031/generated/cache
/Users/vycdev/eyeloop/venv/bin/python -I -S -B -c "print('778_SETUP_BOOT',flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.argv=['results/key_selected_return_20261031/boot754.py','results/dial_fair_bx_20261031/setup778.py'];runpy.run_path(sys.argv[0],run_name='__main__')"
results/dial_fair_bx_20261031/generated/watch778 outer 0 results/dial_fair_bx_20261031/launch778.py
```

For each named job, write a JSON object to `generated/JOB0.next` (or1) and atomically rename it to `JOB0.json`. For example:

```json
{"job":"pilot0","module":"dispatch778","function":"run","args":{"module":"cohort778","function":"cohort","args":{"stage":"pilot","slot":0,"n":256,"small":256,"fence":0,"null_n":64}}}
```

Use unique job names and inspect `generated/<job>.DONE.json` before dependent jobs. Read independent jobs at both slots in parallel; serialize ledger mutations. End with `{"job":"stop0","function":"stop"}` and corresponding slot1. Original failed launch/metadata attempts are preserved as receipts, not repeated as extra scientific trials.
''')
 return dict(files=len(files),bytes=sum(x['bytes']for x in files))
def check(name):
 scripts={'map':'scripts/build_research_map.py','budget':'scripts/check_artifact_budget.py'}
 if name in scripts:
  sys.argv=[str(ROOT/scripts[name])];runpy.run_path(sys.argv[0],run_name='__main__')
 elif name=='map_tests':
  p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(ROOT/'tests/test_research_map.cjs')],capture_output=True,text=True);(G/'map_tests.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stdout+p.stderr;print(p.stdout,flush=True)
 else:raise ValueError(name)
if __name__=='__main__':
 command=sys.argv[1]
 result=check(command)if command in ['map','budget','map_tests']else globals()[command]()
 print(canon(dict(command=command,result=result)),flush=True)
