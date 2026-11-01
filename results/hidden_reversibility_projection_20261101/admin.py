print('PROJECTION830_ADMIN_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent; sys.path.insert(0,str(BASE)); GEN=BASE/'generated'
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
import ast,json,hashlib,datetime,math,subprocess
def write(p,x): p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def pin(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def main():
    mode=sys.argv[1]
    if mode=='prepare':
        files=['recipes.py','algorithms.py','consumer.py','science.py','supervise.py','admin.py']
        for f in files: ast.parse((BASE/f).read_text(),filename=f)
        from recipes import core,boundaries
        models=list(core()); recipes=list(boundaries())
        assert len(models)==380 and len(recipes)==8
        limits=dict(core_weight_matrices={'2':5,'3':45},core_models=380,words_per_model=31,
                    words_per_full_catalogue=11780,complete_catalogues=4,
                    core_physical_law_rows=47120,control_rows_per_attempt=897,max_control_attempts=3,
                    pilot_alternative_and_claim_rows=186,max_materialized_probability_rows=49997,
                    max_object_plus_report_row_occurrences=99994,max_model_records=1616,
                    byte_bound=80551552,
                    byte_derivation='32768*1616 + 512*49997 + 2000000 receipts/log allowance',
                    rational_and_semantic_operation_bound=100000000,
                    operation_derivation='4 core algorithms <=8000000 units; controls <=3*8000000; pilot alternatives <=8000000; consumers, parsing, sealing <=60000000; total <=100000000',
                    max_probability_denominator=2**32,max_fraction_print_characters=22,
                    core_A_hidden_paths_per_catalogue=43800,core_B_transition_rational_operations=451520,
                    cpu_cap=600,preparation_delivery_cpu_allowance=200,worker_cpu_hard_limit=181,
                    science_wall_cutoff='2026-11-01T16:19:35Z',hard_wall_end='2026-11-01T16:49:35Z',
                    forecast_rule='2*(200 + measured workers/supervisors + 2 seconds per launch + whole pilot including launch tails + 20) < 600',
                    counting='A physical row is a materialized model/word rational-law entry; we additionally count both object and full-report occurrences against 100000. Hidden paths are internal operations, never persisted rows.')
        assert limits['byte_bound']==32768*1616+512*49997+2000000
        assert limits['max_materialized_probability_rows']==4*11780+3*897+186
        write(BASE/'LIMITS.json',limits)
        paths=[Path('/Users/vycdev/code/NoitaEyePuzzle/results/prefix_acceptance_normalizer_20261101/boot754.py'),
               BASE.parents[1]/'notes/MARATHON45_20261101.md',BASE.parents[1]/'results/marathon45_20261101/PROOFS.md']
        write(BASE/'INPUT_PINS.json',{str(p):pin(p) for p in paths})
        write(BASE/'START.json',dict(start_utc='2026-11-01T13:49:35Z',prepare_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                synthetic_only=True,proof_status='PROJECTION_THEOREM_COMPLETE',source_outcomes_opened=False,
                inspection_deviation='Initial filename-only rg --files discovery included results instead of exact task directories; no raw/private/Eye content was opened or hashed. All later reads are exact allowlisted files.'))
        print(json.dumps(limits),flush=True)
    elif mode=='pinfreeze':
        head=subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false','rev-parse','HEAD'],text=True).strip()
        names=['PROOF.md','PROTOCOL.md','LIMITS.json','INPUT_PINS.json','recipes.py','algorithms.py','consumer.py','science.py','supervise.py','admin.py']
        p=BASE/'FROZEN_PINS.json'; previous=json.loads(p.read_bytes()) if p.exists() else []
        obj=subprocess.check_output(['git','cat-file','commit',head]); (GEN/('commit_'+head+'.txt')).write_bytes(obj)
        previous.append(dict(commit=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={n:pin(BASE/n) for n in names},raw_commit_pin=pin(GEN/('commit_'+head+'.txt'))))
        write(p,previous); print(head,flush=True)
    elif mode=='manifest':
        files={str(p.relative_to(BASE)):pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()}
        write(BASE/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files.values())))
        print(json.dumps(dict(files=len(files),bytes=sum(x['bytes'] for x in files.values()))),flush=True)
    else: raise ValueError(mode)
if __name__=='__main__': main()
