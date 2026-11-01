print('STEP834_DELIVERY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,signal,json,hashlib,subprocess,time,resource,runpy,io,contextlib
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key]='1'
os.environ.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='pack.threads',GIT_CONFIG_VALUE_0='1',
                 GIT_CONFIG_KEY_1='index.threads',GIT_CONFIG_VALUE_1='1',
                 GIT_CONFIG_KEY_2='maintenance.auto',GIT_CONFIG_VALUE_2='false',
                 GIT_CONFIG_KEY_3='gc.auto',GIT_CONFIG_VALUE_3='0')
initial=time.process_time()
initial_child=resource.getrusage(resource.RUSAGE_CHILDREN)
wall=time.monotonic()
mode=sys.argv[1]
def utc():
    return datetime.now(timezone.utc).isoformat()
def write(name,obj):
    (D/name).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def load(path):
    return json.loads(path.read_bytes())
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)
def digest(path):
    data=path.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def blob(data,kind='blob'):
    return hashlib.sha1(kind.encode()+b' '+str(len(data)).encode()+b'\0'+data).hexdigest()
def pins():
    original='46aad738b86436b72806550f23ac7ed6901dd566'
    raw=git('cat-file','commit',original)
    assert blob(raw,'commit')==original
    (D/'FREEZE_ORIGINAL.txt').write_bytes(raw)
    paths=['.gitignore','PROOF.md','PROTOCOL.md','engine.py','consumer.py','worker.py','supervise.py']
    entries={}
    for name in paths:
        path=D/name
        data=path.read_bytes()
        original_blob=git('rev-parse',original+':'+str(path.relative_to(ROOT))).decode().strip()
        assert blob(data)==original_blob
        entries[name]=dict(git_blob=original_blob,**digest(path))
    boot=ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'
    write('FROZEN_PINS.json',dict(original_commit=original,original_utc='2026-11-01T14:48:22Z',
          original_commit_object_sha256=hashlib.sha256(raw).hexdigest(),sources=entries,
          bootstrap=dict(path=str(boot),**digest(boot)),one_author=True,claims_disclosed=True,
          scientific_repairs=0,post_pilot_scientific_changes=0))
    write('ACCOUNTING.json',dict(frozen_precheck='PROTOCOL.md in original46aad738; this is a delivery transcription',
          catalogue_passes=4,body_rows_per_pass=2304,epsilon_rows_per_pass=256,
          encode_reencode_charge=18432,three_mutant_arm_encode_reencode_charge=6912,
          consumer_routes=22,consumer_physical_charge=50688,inclusive_physical_charge=76032,physical_cap=100000,
          producer_report_occurrences=22,parsed_report_occurrence_charge=22,
          pair_tables_per_occurrence=128,atom_cells_per_occurrence=93312,
          inclusive_pair_table_occurrence_charge=5632,inclusive_atom_occurrence_charge=4105728,
          complete_core_histogram_key_pair_increments_per_primary=16384,
          independent_key_factory_pairs_per_source_pair=16384,
          accounting_qualification='Full-route conservative charges include shortened reports and early rejections; not a claim every consumer visited every cell',
          preparation_shell_git_delivery_reserve_cpu=200,tail_seconds_per_scientific_probe_handle=2,
          awake_start_utc='2026-11-01T14:36:36Z',paper_and_freeze_complete_utc='2026-11-01T14:48:22Z',
          paper_elapsed_seconds_upper=706,hard_deadline_utc='2026-11-01T17:36:36Z',
          science_cutoff_utc='2026-11-01T17:06:36Z'))

def history():
    assert (D/'REBUILD.json').exists()
    allow=load(D/'HISTORICAL_ALLOWLIST.json')['paths']
    hist={path:digest(ROOT/path) for path in allow}
    old=load(ROOT/'results/marathon45_20261101/SCIENCE_FINAL.json')['S1']
    current=load(D/'REBUILD.json')['summary']
    agrees={m:{field:old[m][field]==current[m][field]
               for field in ('first_different','second_equal','third_equal','joint')} for m in ('P','F')}
    obj=load(G/'rebuild'/'OBJECT.json')
    marginal_checks=[]
    from collections import Counter
    for m in ('P','F'):
        for s,prior in old[m]['hist'].items():
            now=Counter(','.join(r['w']) for r in obj['rows'] if r['m']==m and r['s']==s)
            marginal_checks.append(dict(model=m,source=s,equal=dict(now)==prior))
    assert all(v for m in agrees.values() for v in m.values())
    assert all(r['equal'] for r in marginal_checks)
    original=load(ROOT/'results/marathon45_20261101/CONTROLS_ORIGINAL.json')
    repaired=load(ROOT/'results/marathon45_20261101/CONTROLS.json')
    assert 'no final-consumer sensitivity credit' in original['qualification']
    assert 'pre-pilot' in repaired['qualification']
    for path in allow:
        assert git('show','HEAD:'+path)==(ROOT/path).read_bytes()
    write('HISTORICAL_COMPARISON.json',dict(utc=utc(),status='AGREEMENT_ON_S1_COMMITTED_SUMMARIES',
          performed_after_complete_rebuild_seals=True,metrics=agrees,marginals=marginal_checks,
          historical_pins=hist,original_route_qualification=original['qualification'],
          repaired_route_qualification=repaired['qualification'],
          original_controls_retroactively_repaired=False,
          old_wrong_feedback_address_control='Actually prefix metadata; integrity credit only, per original note',
          exact_all_pair_and_support_results='New independent tiny-case extension; no historical full-pair bulk comparison claimed',
          six_new_scope='829 six scoped NEW, six extensions; eight-new preference unmet',
          cadence='Recommend completed834 S1 independent load-bearing replication only',
          historical_810_miss_preserved=True,native_S2_projection_reruns=False,ignored_historical_bulk_read=False))

def manifest():
    entries={str(p.relative_to(D)):digest(p) for p in sorted(G.rglob('*')) if p.is_file()}
    write('GENERATED_MANIFEST.json',dict(utc=utc(),files=entries,total_bytes=sum(e['bytes'] for e in entries.values()),
                                      ignored=True,regeneration='REPRODUCE.md'))

def checks():
    frozen=load(D/'FROZEN_PINS.json')
    for name,meta in frozen['sources'].items():
        data=(D/name).read_bytes()
        assert blob(data)==meta['git_blob'] and hashlib.sha256(data).hexdigest()==meta['sha256']
    assert digest(Path(frozen['bootstrap']['path']))['sha256']==frozen['bootstrap']['sha256']
    for path,meta in load(D/'HISTORICAL_COMPARISON.json')['historical_pins'].items():
        assert digest(ROOT/path)==meta
    # Seal verification only; never another catalogue or consumer replay.
    for stage in ('controls','pilot','main','rebuild'):
        for name,meta in load(G/stage/'SEALED.json').items():
            assert digest(G/stage/name)==meta
    controls=load(D/'CONTROLS.json')
    print(json.dumps(dict(status=load(D/'REBUILD.json')['status'],
       controls=[dict(name=r['name'],accepted=r['accepted'],errors=r['consumer']['errors'],
                      fork=r['decision']['fork'],credit=r['credit']) for r in controls['receipts']]),indent=2))
    output=io.StringIO()
    with contextlib.redirect_stdout(output):
        try:
            runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
        except SystemExit as exc:
            assert exc.code in (None,0)
    print(output.getvalue(),end='')
    write('DELIVERY_CHECKS.json',dict(utc=utc(),artifact_check=output.getvalue(),frozen_sources_unchanged=True,
           historical_pins_unchanged=True,all_output_seals_unchanged=True,additional_catalogues=0,
           original_freeze_id_preserved=frozen['original_commit'],current_head=git('rev-parse','HEAD').decode().strip(),
           raw_freeze_commit_hash_valid=blob((D/'FREEZE_ORIGINAL.txt').read_bytes(),'commit')==frozen['original_commit']))

def summary():
    science=[json.loads(x) for x in (D/'RUNTIME.jsonl').read_text().splitlines()]
    adminfile=D/'ADMIN_RUNTIME.jsonl'
    admin=[json.loads(x) for x in adminfile.read_text().splitlines()] if adminfile.exists() else []
    handles=[h for r in science for h in r['handles']]
    measured=sum(r['measured_inclusive_cpu'] for r in science)
    administrative=sum(r['cpu'] for r in admin)
    charged=200+measured+administrative+2*len(handles)+1
    assert charged<600 and all(h['collected'] for h in handles)
    result=dict(utc=utc(),status='REPLICATION_COMPLETE',supervised_science_probe_cpu=measured,
       measured_administration_cpu_so_far=administrative,preparation_shell_git_delivery_cpu_charge=200,
       handle_tail_cpu_charge=2*len(handles),delivery_exit_tail_charge=1,
       conservative_inclusive_cpu=charged,final_reporting_cpu_bound=225,
       own_science_probe_handles=len(handles),all_owned_handles_collected=True,
       startup_stalls=sum(bool(h.get('startup_stall')) for h in handles),relaunches=sum(len(r['handles'])-1 for r in science),
       unintended_worker_failures=0,pre_pilot_repairs=0,post_pilot_repairs=0,
       hard_cap_cpu=600,physical_rows=76032,physical_cap=100000,
       elapsed_awake_seconds=datetime.now(timezone.utc).timestamp()-datetime(2026,11,1,14,36,36,tzinfo=timezone.utc).timestamp(),
       readable_Eye_text=False,Eye_access=False,owner_gate_used=False,
       charge_qualification='200-second conservative allocation includes all preparation, non-supervised tools, Git/push/rebase and delivery; measured administration is added again conservatively')
    assert charged<225
    write('RUNTIME_SUMMARY.json',result)
    print(json.dumps(result,indent=2))

if mode=='pins': pins()
elif mode=='history': history()
elif mode=='manifest': manifest()
elif mode=='checks': checks()
elif mode=='summary': summary()
else: raise SystemExit('unknown administrative mode')
usage=resource.getrusage(resource.RUSAGE_CHILDREN)
cpu=time.process_time()-initial+usage.ru_utime+usage.ru_stime-initial_child.ru_utime-initial_child.ru_stime
with (D/'ADMIN_RUNTIME.jsonl').open('a') as f:
    f.write(json.dumps(dict(utc=utc(),stage=mode,cpu=cpu,wall=time.monotonic()-wall),sort_keys=True)+'\n')
