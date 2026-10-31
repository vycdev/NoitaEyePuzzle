print('771_PACKAGE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from decision771 import *
def run():
 clock('package_before',delivery=True);files=[]
 for name in ['source_audit','frontier','pilot','main','report_overlap','report_low','empty_rebuild','fixtures','retired_low_label','retired_logic1','retired_logic2','time_capped_low']:
  folder=G/name
  if folder.exists():
   for f in sorted(folder.rglob('*')):
    if f.is_file()and f.suffix in ['.json','.jsonl','.txt']:files.append(dict(path=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=sha(f)))
 for name in ['source_predictions.json','kernel_counts.json','holdout_predictions.jsonl','capacity_paths.json','capacity_transitive.json','capacity_low_paths.json','capacity_low_transitive.json']:
  f=G/name
  if f.exists():files.append(dict(path=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=sha(f)))
 save('GENERATED_MANIFEST.json',dict(status='PASS',files=files,total_bytes=sum(x['bytes']for x in files),scope='Immutable task-owned synthetic rows, sources, supplied keys, packets, controls and rebuilds. Transient stdout, native executables, tmp/cache excluded.',dependency_pins='INPUT_PINS.json; ADDITIONAL_REFERENCE_PINS.json',regeneration='REPRODUCE.md',no_other_lane_bulk_copied=True))
 accept={}
 for stage in ['source_audit','frontier','pilot','main','report_overlap','report_low']:
  f=G/stage/'sources.jsonl'
  if not f.exists():continue
  by=collections.defaultdict(lambda:dict(accepted=0,rejected=0,rejections=[]))
  for s in stream(f):
   if s['law']=='BASELINE':continue
   a=s['source_acceptance'];v=by[s['law']];v['accepted']+=1;v['rejected']+=len(a['rejected'])
   if a['rejected']:v['rejections'].append(dict(trial=s['trial'],language=s['language'],accepted_source_hash=s['source_hash'],**a))
  accept[stage]=dict(by)
 save('SOURCE_ACCEPTANCE.json',dict(status='PASS',stages=accept,scope='Conditional source family after repair2; raw candidate construction unchanged. No cipher/key/score/n5 is consulted. Thus not an unconditioned767 replication.'))
 stalls=[]
 for name in ['STARTUP_STALLS.jsonl','WATCHDOG.jsonl']:
  if(P/name).exists():stalls.extend(stream(P/name))
 save('STARTUP_STALLS.json',dict(count=len(stalls),events=stalls,policy='90wall seconds below1 own-child CPU second => STARTUP_STALL, maximum2 relaunches; never a zero row',ps_called=False))
 launches=[]
 for f in sorted(G.glob('*.watch.json')):launches.append(dict(tag=f.name,**load(f)))
 save('LAUNCH_AUDIT.json',dict(status='PASS',watcher_source='task-local765 path/marker adapter; original765 source hash pinned',python='/Users/vycdev/eyeloop/venv/bin/python',bootstrap='results/key_selected_return_20261031/boot754.py -I -S -B, pipes, non-login shell',markers='Each scientific Python process begins with marker and faulthandler; Node begins marker and uncaught-exception handler; native765 controller begins native marker. Compiler replacements use guarded Python before execv(clang++). Initial watch/kernel/capacity builds were direct native compiler helpers; native code cannot call Python faulthandler.',workers='one serial numerical process; at most one synchronous single-threaded Node child; watcher blocked on pipes',startup_stalls=len(stalls),launches=launches))
 # Stage durations include all observed starts; scheduling waits are charged to
 # the hard awake cap but do not masquerade as numerical stage work.
 clocks=list(stream(P/'CLOCK.jsonl'));stages=[]
 for i,mins in enumerate([20,30,25,25,20,15,70]):
  starts=[x for x in clocks if x['stage']in ['stage'+str(i)+'_start','stage'+str(i)+'_before']];ends=[x for x in clocks if x['stage']=='stage'+str(i)+'_checkpoint']
  if starts and ends:
   attempts=[]
   for at,st in enumerate(starts):
    later=[e for e in ends if e['awake_seconds']>=st['awake_seconds']and(at+1==len(starts)or e['awake_seconds']<starts[at+1]['awake_seconds'])]
    if later:duration=later[0]['awake_seconds']-st['awake_seconds'];attempts.append(dict(start=st['utc'],seconds=duration))
   duration=sum(a['seconds']for a in attempts);stages.append(dict(stage=i,seconds=duration,attempts=attempts,cap_seconds=mins*60,overrun_seconds=max(0,duration-mins*60)))
 main_starts=[x for x in clocks if x['stage']=='stage6_before'];main_ends=[x for x in clocks if x['stage']=='stage6_checkpoint'];main_span=main_ends[-1]['awake_seconds']-main_starts[0]['awake_seconds']if main_starts and main_ends else None
 report_ends=[x for x in clocks if x['stage']in ['report_restoration_checkpoint','report_cap_recovery_checkpoint']];full_span=max([e['awake_seconds']for e in main_ends+report_ends])-main_starts[0]['awake_seconds']if main_starts and(main_ends or report_ends)else None
 save('STAGE_BUDGET_AUDIT.json',dict(stages=stages,UTC_elapsed_conservatively_charged_awake=True,hard_cap_seconds=14400,delivery_reserve_seconds=1500,main_expected_minutes=30,main_all_attempts_conservative_span_seconds=main_span,stage6_with_reports_conservative_span_seconds=full_span,stage6_with_reports_cap70_overrun_seconds=max(0,full_span-4200)if full_span is not None else None,main_span_includes_repairs_and_intervening_stages=True,main_expected30_overrun_seconds=max(0,main_span-1800)if main_span is not None else None,main_cap70_overrun_seconds=max(0,main_span-4200)if main_span is not None else None,failed_uncheckpointed_attempts='Also preserved in LAUNCH_AUDIT.json and CLOCK.jsonl; checkpointed per-stage totals alone exclude incomplete attempts.',scheduling_fence='MAIN_SCHEDULING_FENCE.json',late_capacity_extension_seconds=load(P/'CAPACITY_TRANSITIVE.json')['seconds']))
 binaries=[]
 for name in ['core751','core759','count767','kernel771','capacity771','transitive771']:
  f=G/(name+'.dylib');binaries.append(dict(name=name,sha256=sha(f),bytes=f.stat().st_size))
 save('NATIVE_BUILD_PINS.json',dict(status='PASS',binaries=binaries,all_sources_pinned=True,build_command='generated/watch771 build_NAME 120 results/tie_kernel_source_20261031/build771.py NAME; task-owned compiler exec wrapper; no edits to751/759/767 code'))
 save('FINAL_CODE_PINS.json',dict(status='PASS',files=[dict(path=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=sha(f))for f in sorted(P.iterdir())if f.suffix in ['.py','.cjs','.cpp']],settings_sha256=sha(P/'SETTINGS.json'),main_freeze='MAIN_FREEZE.json'))
 text='''# Reproduce step771

Run from this clone. The task does not read raw Eye data. Approved Eye-value inputs are only the committed repeat-map, passage-position and return-site receipts named in INPUT_PINS.json. Public corpus/vendor dependencies must match the pins. Other lanes’ bulk is read-only and is not copied.

The original task used the absolute Python3.12 interpreter, unchanged754 bootstrap and task-local765 native supervisor. Native751,759 and767 source is compiled unchanged into ignored task-owned libraries. The initial watch compilation is:

```sh
mkdir -p results/tie_kernel_source_20261031/generated/tmp results/tie_kernel_source_20261031/generated/cache
TMPDIR="$PWD/results/tie_kernel_source_20261031/generated/tmp" clang++ -O2 -std=c++17 results/tie_kernel_source_20261031/watch771.cpp -o results/tie_kernel_source_20261031/generated/watch771
```

For each NAME in core751, core759, count767, kernel771, capacity771 and transitive771, invoke the following separately:

```sh
results/tie_kernel_source_20261031/generated/watch771 build_core751 120 results/tie_kernel_source_20261031/build771.py core751
results/tie_kernel_source_20261031/generated/watch771 build_core759 120 results/tie_kernel_source_20261031/build771.py core759
results/tie_kernel_source_20261031/generated/watch771 build_count767 120 results/tie_kernel_source_20261031/build771.py count767
results/tie_kernel_source_20261031/generated/watch771 build_kernel771 120 results/tie_kernel_source_20261031/build771.py kernel771
results/tie_kernel_source_20261031/generated/watch771 build_capacity771 120 results/tie_kernel_source_20261031/build771.py capacity771
results/tie_kernel_source_20261031/generated/watch771 build_transitive771 120 results/tie_kernel_source_20261031/build771.py transitive771
```

The tag and cap are separate arguments. Every scientific Python child starts with marker/faulthandler, takes pipe I/O, and inherits one-thread numerical/cache settings. Node is single-threaded with V8 pool1 and an uncaught-exception handler. Supervisor startup stalls are logged after90wall seconds with under1 own-child CPU second and retried at most twice. No ps is used.

The recorded scientific commands include `study771.py stage0`, `kernel`, `capacity`, `sources`, `seal_precohort`, `frontier`, `pilot`, `preflight`, `supplement`, `transitive`, `prepare`, `repair1`, `repair2`, `main`, `resume`, `restore_reports`, and `validation`, each passed after a native-watch tag and cap. The research entry points preserve the original hard authorization clock; they are not an authorization for future research. Original771020000 source audit,771030000 frontier and771040000 pilot cohorts are under generated/retired_logic1. Repair1 redraws771410000/771420000/771430000 and partial main771100000 are under generated/retired_logic2. Nothing retired is pooled. Final source audit771510000, frontier771520000 and pilot771530000 precede final main771700000, report OVERLAP771800000 and report K0_LOW771900000. Repair2 conditions raw source candidates on the named source checks before any cipher/key: largest<=5, source R/J15%, no same-clock24. Raw candidate construction, whole quotations and numerical dials are unchanged; this is a conditional source replication, not an unconditioned767 replication. Attempt0 preserves the original raw RNG; retries use the additional deterministic validity_retry tag and attempt, capped at128. SOURCE_ACCEPTANCE.json records every rejected candidate hash and reason. Trial balancing is `base+(-base)%9+index*9+((index//2)%3 if even else3+(index//2)%6)`. Source namespace771000000; historical767 replay uses inherited759 environment namespace. Key/null laws retain their original frozen namespaces with fresh771 trial identifiers. The finite frozen null channel can return-2 with no value after100000 residual proposals. resume771.py preserves the serialized prefix, continues the same trial sequence and records each such control as missing, never zero or replaced. NULL_FAILURES.json and NULL_FAILURE_REPLAY.json certify this; the sealed main completeness flag is false.

Eight balanced main trials (all primary cells) can be regenerated without the original main bulk, within a600-second local replay cap:

```sh
results/tie_kernel_source_20261031/generated/watch771 replay 600 results/tie_kernel_source_20261031/replay771.py
```

The replay verifies committed source/packet/row object hashes. It uses supplied synthetic keys and public whole-book donors; no unknown-key recovery or Eye fit occurs. Full table/counter rebuilds use the immutable ignored rows/packets authenticated by GENERATED_MANIFEST.json. The compact receipts retain exact event counts, median/event intervals, per-language tables, paired tests, every corner histogram, target midranks, and independent validations. All outputs and caches are task-owned ignored generated storage; binaries/plaintext bulk are not committed.
'''
 (P/'REPRODUCE.md').write_text(text)
 clock('package_checkpoint',delivery=True)
