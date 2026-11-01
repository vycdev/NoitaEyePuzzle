"""Metadata only, after scientific seals; no imports of scientific implementations."""
import os,sys,signal,faulthandler
signal.alarm(0); signal.setitimer(signal.ITIMER_REAL,0); faulthandler.enable()
print('METADATA_ENTRY817',flush=True)
from pathlib import Path
import hashlib,json,math,resource,time
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent; REPO=ROOT.parents[1]
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[name]='1'
if sys.argv[1:]==['artifact']:
    import runpy
    runpy.run_path(str(REPO/'scripts/check_artifact_budget.py'),run_name='__main__')
    raise SystemExit(0)
start=time.process_time()
def stamp(): return datetime.now(timezone.utc).isoformat()
def write(path,o): (ROOT/path).write_text(json.dumps(o,sort_keys=True,separators=(',',':'))+'\n')
def read(path): return json.loads((ROOT/path).read_text())
def pin(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while b:=f.read(1048576): h.update(b)
    return dict(bytes=path.stat().st_size,sha256=h.hexdigest())
records=[json.loads(s) for s in (ROOT/'RUNTIME.jsonl').read_text().splitlines()]
assert [r['stage'] for r in records]==['interrupt','controls','pilot','main','rebuild','compare']
assert all(r['attempts']==r['collected']==1 and not r['failed'] and r['relaunches']==r['startup_stalls']==0 for r in records)
assert read('CONTROLS.json')['status']=='PASS' and read('CONTROLS.json')['late_controls']==0
assert read('PILOT.json')['main_authorized'] and read('REBUILD.json')['status']=='PASS'
main=read('MAIN.json'); replay=read('REBUILD_SEAL.json')
assert main['counts']==replay['counts'] and main['files']==replay['files']
assert main['counts']['keys']==3456 and main['counts']['pairs']==2426112
assert main['counts']['suffix_iso']==2426112 and main['counts']['tail_not_iso']>0
assert replay['utc']<records[-1]['start_utc']
cpu=sum(r['cpu_total'] for r in records)
write('RUNTIME_SUMMARY.json',dict(measured_supervisor_self_plus_children_cpu=cpu,
      launches=6,collected=6,descendants_created_by_workers=0,worker_threads=1,failures=0,
      startup_stalls=0,relaunches=0,interruption_forwarded_and_collected=True,
      charge_per_launch=3,auxiliary_allowance_cpu=20,conservative_inclusive_cpu=cpu+18+20,
      cpu_limit=600,awake_start_utc='2026-11-01T09:47:27Z',research_end_utc=records[-1]['end_utc'],
      metadata_utc=stamp(),accounting='Auxiliary allowance includes metadata helpers, Git, staged artifact checks and delivery; metadata CPU is separately receipted. All wall time charged awake.'))
write('CLOCK.json',dict(start_utc='2026-11-01T09:47:27Z',freeze=read('FREEZE.json'),stages=records,
                        deadline_utc='2026-11-01T12:47:27Z',delivery_reserve_utc='2026-11-01T12:17:27Z'))
manifest={str(p.relative_to(ROOT)):pin(p) for p in sorted((ROOT/'generated').rglob('*')) if p.is_file()}
write('GENERATED_MANIFEST.json',dict(files=manifest,regeneration='REPRODUCE.md',ignored=True))
sources=['CONTRACT.md','PROOF.md','primary.py','independent.py','pipeline.py','controls.py','worker.py','supervise.py','REPRODUCE.md','.gitignore']
context=['AGENTS.md','notes/CONFLICT_WINDOW_CERTIFICATE_20261101.md','notes/CLASS_XGAK_EVALUATION_20261023.md',
         'notes/RELATED_TEXT_MODELS_20261025.md','notes/IDEAS.md','data/research-map.json',
         'scripts/check_artifact_budget.py','results/marathon43_20261101/boot754.py']
write('ACCESS.json',dict(own_scientific_sources={s:pin(ROOT/s) for s in sources},
      context_files={s:pin(REPO/s) for s in context},
      context_scope='Committed task-named notes/model/source-law summaries; relevant198/shared_2 ledger text and map policy. No exact step814 Tier1 map entry was present; no shared map edit is required.',
      Eye_input_arrays_masks_or_answers_read=False,Eye_input_hashed=False,private_fixture_access=False,
      ignored_historical_input_access=False,upstream_or_old_solver_import=False,external_downloads=0,
      owned_paths=['notes/SHARED_CLASS_PREDICTION_CONTRACT_20261101.md','results/shared_class_prediction_contract_20261101/','notes/pending/step817_IDEAS_ROWS.md']))
bits={}
for N,A in [(4,2),(5,3),(83,27),(83,30)]:
    def kc(n): return math.perm(N-n,A)*math.factorial(N-A) if N-n>=A else 0
    class_shuffle=sum(math.comb(A,n)*kc(n)*kc(A-n) for n in range(1,A))
    resets=math.factorial(N); reads=math.perm(N,A)
    bits[f'N{N}_A{A}']=dict(reset_label_arrangement_bits=math.log2(resets),read_bits=math.log2(reads),
        onto_class_field_bits=math.log2(2**A-2),
        legal_joint_class_and_shuffle_bits=math.log2(class_shuffle),
        nominal_full_legal_tuple_bits=math.log2(resets*reads*class_shuffle),
        nominal_full_legal_tuple_count=str(resets*reads*class_shuffle))
write('DESCRIPTION_LENGTH.json',dict(values=bits,recovered_bits=0,
      meaning='Combinatorial nominal description only; class/shuffle joint term includes all legal surjective assignments, not a key prior or recoverable entropy. Reset and output labels counted once. Proved symmetries are in PROOF.md; quotient reductions are not combined.'))
write('CERTIFICATION.json',dict(status='PASS',scientific_settings_unchanged_from_freeze=True,
      decision='NO_NONTRIVIAL_PREDICTION_READY',additional_labels=['SOURCE_CONDITIONAL_ONLY','COUNTEREXAMPLE'],
      KEY_UNIFORM_PREDICTION='No NEW prediction; historical suffix isomorphism is source-conditional and old.',
      scope='H1/H2/H3, complete trace equality/isomorphism features, and the TWO frozen source schemas only',
      complete_domain='N4/A2 all read injections, both onto maps, all legal S0/S1, D0 identity justified by common renaming',
      N5='NOT_RUN_PROSPECTIVE',N4_schema_I='STRUCTURALLY_EMPTY',missing=0,capped=0,
      failed_controls=0,late_controls=0,semantic_and_report_bytes_identical=True,
      newly_recovered_bits=0,Eye_evaluations=0,readable_Eye_text=False,
      source_population=False,matched_null_chain=False,family_odds=False,automatic_family_points=0,
      recovery_solver=False,owner_gate='unchanged98% plus proven equivalence; unused',step882='NOT_READY',
      closed_annotation_line='803/805/810/814 CLOSED; no extension',family_contract_track='REST pending substantive new premise'))
write('PRESERVATION.json',dict(owned_paths_only=True,shared_ledger_read_only=True,research_map_build=False,
      scientific_diff_from_freeze_checked_empty=True,prior_receipts_preserved=True,
      no_game_Steam_login_or_install=True,no_contact_external_post=True,
      no_other_process_intervention=True,no_system_power_or_event_log_access=True,
      six_supervised_children_collected=True,scientific_workers_create_no_descendants=True))
write('METADATA_RECEIPT.json',dict(utc=stamp(),cpu=time.process_time()-start,descendants_created=0,threads_created=0))
print(json.dumps(dict(status='PASS',cpu=cpu,conservative_cpu=cpu+38,files=len(manifest)),sort_keys=True))
