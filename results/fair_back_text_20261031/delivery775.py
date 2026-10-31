"""Delivery-only receipts, public input pins, manifests and local checks."""
from base775 import *
def syntax_check():
 clock('helper_syntax_before');checked=[]
 for p in sorted(D.glob('*.py')):compile(p.read_bytes(),str(p),'exec');checked.append(dict(name=p.name,sha256=sha(p)))
 save('HELPER_SYNTAX_CHECK.json',dict(passed=True,files=checked,no_execution_or_new_draw=True));return dict(passed=True,files=len(checked))
def public_pins():
 clock('delivery_public_pins_before',delivery=True);path=ROOT/'results/eye_map_source_20261030/generated/books.json';books=S.books();assert canon(books)==canon(read(path));save('PUBLIC_SOURCE_PINS.json',dict(file=str(path),file_sha256=sha(path),cached_equals_file=True,objects=[dict(book=b['book'],language=b['language'],alphabet=b['alphabet'],characters=len(b['text']),text_sha256=hashlib.sha256(b['text'].encode()).hexdigest(),object_hash=digest(b))for b in books]));return dict(books=len(books))
def repairs():
 clock('delivery_repair_audit_before',delivery=True);r=read(D/'REPAIRS.json');r['precohort_no_value']=[
 dict(issue='Wrong W4 body index caught by first import assertion; spare corrected from4 to7.',cipher_values_existed=False),
 dict(issue='Concurrent first imports raced on task-local shared-library symlink creation; links complete before relaunch.',cipher_values_existed=False),
 dict(issue='Saved-only recount import lacked isolated772 module search path; fixed before any cipher cohort.',cipher_values_existed=False),
 dict(issue='Non-atomic job rewrite was read during truncation and one worker exited; relaunched with safe reader and atomic replacement thereafter.',cipher_values_existed=False),
 dict(issue='Auxiliary partial-run fixture was imported before its edit; its replay passed before first cipher cohort.',cipher_values_existed=False)]
 r['bookkeeping'].append(dict(issue='Worker0 retains the original job-loop implementation; only the job reader/reloader changed on disk before freeze. Both workers execute the same frozen scientific modules, and all jobs after the transient error are atomically replaced. The I/O-only controller difference changes no generated or measured value.',measurements_identical=True))
 r['postcohort_no_value']=read(D/'NO_VALUE_FIXES.json')if(D/'NO_VALUE_FIXES.json').exists()else[]
 save('REPAIRS.json',r);s=state()
 for k in ['logic_repairs','no_value_repairs','formatting_repairs']:assert s[k]==r[k]
 save('EXECUTION_AUDIT.json',dict(startup_stalls=list(rows(D/'STARTUP_STALLS.jsonl'))if(D/'STARTUP_STALLS.jsonl').exists()else[],repairs=r,watchdog_source=sha(ROOT/'results/solver_portfolio_eye_20261031/watch765.cpp'),watchdog_task_copy=sha(G/'watch775.cpp'),mechanical_watchdog_change='Only results output directory string765→775; process clocks,90second<1CPU threshold and maximum2retries unchanged.',numerical_workers=2,numerical_threads_per_worker=1,no_ps=True,no_raw_Eye=True,delivery_reserve_seconds=1500));return dict(repairs=r)
def compact():
 import reduce775 as V
 clock('delivery_compact_before',delivery=True);changes=[];z=read(D/'MAIN_TABLES.json');beforelabel=V.finalizer(z['decision'])
 for p in sorted(D.glob('*.json')):
  if p.stat().st_size<=1024*1024:continue
  obj=read(p);h=digest(obj);oldsize=p.stat().st_size;p.write_text(canon(obj)+'\n');assert digest(read(p))==h;changes.append(dict(file=p.name,before_size=oldsize,after_size=p.stat().st_size,canonical_hash=h))
 if changes:
  r=read(D/'REPAIRS.json');r['formatting_repairs']+=1;r.setdefault('formatting_only',[]).append(dict(ordinal=r['formatting_repairs'],issue='Minify oversized committed JSON metadata; canonical objects and all values identical.',files=changes));save('REPAIRS.json',r);s=state();s['formatting_repairs']=r['formatting_repairs'];seal(s);assert V.finalizer(z['decision'])==beforelabel
 save('ARTIFACT_COMPACTION.json',dict(changes=changes,primary_label_unchanged=True));return dict(files=len(changes))
def manifest():
 clock('delivery_manifest_before',delivery=True);out=[]
 stable_dirs=['pilot','main','report','indel','control','empty_rebuild','replay0','replay1','power_ledger']
 paths=[p for name in stable_dirs for p in(G/name).rglob('*')if p.is_file()and not p.is_symlink()]
 paths +=[G/n for n in ['source_audit.jsonl','SOURCE_AUDIT_DETAILS.json','GIANT_BLOCKS.json','POWER_BOUNDARIES.json','watch775.cpp','watch775']if(G/n).exists()]
 for p in sorted(set(paths)):
  h=hashlib.sha256()
  with p.open('rb')as fp:
   for block in iter(lambda:fp.read(1024*1024),b''):h.update(block)
  out.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=h.hexdigest()))
 save('GENERATED_MANIFEST.json',dict(files=out,total_bytes=sum(v['bytes']for v in out),excluded='Live JOB files, worker launch/watch logs, tmp/cache and library symlinks. Libraries are separately pinned. Scientific bulk directories are closed before hashing.',regeneration='REPRODUCE.md'));checkpoint('delivery_manifest',files=len(out));return dict(files=len(out),bytes=sum(v['bytes']for v in out))
def check(which):
 clock('delivery_check_before',delivery=True,check=which);import runpy,contextlib,io
 # Per-command Git configuration also covers Git calls inside the unchanged
 # artifact checker; no persistent repository/global Git setting is changed.
 envkeys={'GIT_CONFIG_COUNT':'4','GIT_CONFIG_KEY_0':'pack.threads','GIT_CONFIG_VALUE_0':'1','GIT_CONFIG_KEY_1':'index.threads','GIT_CONFIG_VALUE_1':'1','GIT_CONFIG_KEY_2':'maintenance.auto','GIT_CONFIG_VALUE_2':'false','GIT_CONFIG_KEY_3':'gc.auto','GIT_CONFIG_VALUE_3':'0'};os.environ.update(envkeys)
 script=ROOT/'scripts'/('build_research_map.py'if which=='map'else'check_artifact_budget.py');oldargv=sys.argv[:];sys.argv=[str(script)];capture=io.StringIO();rc=0
 try:
  with contextlib.redirect_stdout(capture),contextlib.redirect_stderr(capture):
   try:runpy.run_path(str(script),run_name='__main__')
   except SystemExit as e:rc=e.code or 0
 finally:sys.argv=oldargv
 save('CHECK_'+which.upper()+'.json',dict(exit=rc,output=capture.getvalue(),per_command_git=envkeys));assert rc==0,capture.getvalue();return dict(exit=rc)
def stage_audit():
 entries=list(rows(D/'CLOCK.jsonl'))
 def span(start,end,before=None):
  aa=[x for x in entries if x['stage']in start and(before is None or x['awake_seconds']<before)];bb=[x for x in entries if x['stage']in end and(before is None or x['awake_seconds']<before)]
  if not aa or not bb:return None
  lo=min(x['awake_seconds']for x in aa);hi=max(x['awake_seconds']for x in bb);return dict(start_awake=lo,end_awake=hi,seconds=hi-lo)
 first_main=min(x['awake_seconds']for x in entries if x['stage']=='main_worker_before')
 stages=dict(stage0=dict(start_awake=0,end_awake=next(x['awake_seconds']for x in entries if x['stage']=='stage0_checkpoint')),stage1=span(['worker_job_before'],['stage1_roots_checkpoint']),stage2=span(['stage2_before'],['stage2_checkpoint']),stage3=span(['stage3_power_before','stage3_before'],['stage3_pilot_checkpoint','stage3_power_checkpoint'],before=first_main),stage4=span(['main_worker_before'],['report_only_complete']),stage5=span(['stage5_before'],['stage5_checkpoint']),validation=span(['validation_part_before'],['validation_checkpoint']))
 stages['stage0']['seconds']=stages['stage0']['end_awake'];extra=max(0,stages['validation']['seconds']-1200);unused_main=max(0,6600-stages['stage4']['seconds']);assert extra<=unused_main
 save('STAGE_BUDGET_AUDIT.json',dict(stages=stages,hard_cap_seconds=14400,delivery_reserve_seconds=1500,primary_allocation=read(D/'MAIN_ALLOCATION.json'),no_stage_cut=True,validation_nominal_seconds=1200,validation_over_nominal_seconds=extra,borrowed_from_unused_main_seconds=extra,main_unused_nominal_seconds=unused_main,qualification='Stages0–2 include overlapping independent work on two workers; saved-only supplements have zero weight. The stage1 envelope starts with the first worker job and excludes its later descriptive supplements. Source/physical checks and regenerations finished first; canonical and power replay plus controller scheduling exceeded the nominal20-minute validation allocation. That excess uses unused main time, is disclosed, and remains within the4-hour hard cap. No cell was cut.'))
 return dict(stages=stages)
