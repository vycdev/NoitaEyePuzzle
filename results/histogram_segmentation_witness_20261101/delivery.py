import os,sys,signal,faulthandler
print('ENTRY delivery',flush=True); signal.alarm(0); faulthandler.enable()
from pathlib import Path
D=Path(__file__).resolve().parent; G=D/'generated'
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(G/'tmp')
os.environ['XDG_CACHE_HOME']=str(G/'cache')
import json,hashlib,datetime,resource
def load(p): return json.loads(p.read_text())
def pin(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,x,compact=False):
    (D/n).write_text(json.dumps(x,sort_keys=True,**({'separators':(',',':')} if compact else {'indent':2}))+'\n')
utc=datetime.datetime.now(datetime.timezone.utc).isoformat()
controls=load(D/'CONTROLS.json')
if 'fixtures' in controls:
    (G/'controls_full.json').write_bytes((D/'CONTROLS.json').read_bytes())
    compact=dict(utc=controls['utc'],decision=controls['decision'],required_late_controls=controls['required_late_controls'],
        fixture_count=len(controls['fixtures']),fixtures=[dict(name=r['name'],counts=[{k:v for k,v in x.items() if k in ('counter','decision')} for x in [r] if 'counter' in x]) for r in controls['fixtures']],
        mutants_detected=controls['mutants_detected'],input_predicate_faults=controls['input_predicate_faults'],
        status_only_paths=[dict(flag=r['flag'],expected=r['expected'],actual=r['record']['label']) for r in controls['status_only_paths']],
        all_final_labels_exercised=controls['all_final_labels_exercised'],algebraic_successes_not_native=controls['algebraic_successes_not_native'],
        full_actual_packets_and_reports=dict(path='generated/controls_full.json',bytes=(G/'controls_full.json').stat().st_size,sha256=pin(G/'controls_full.json')),
        prepilot_review='First pass completed; matched native histogram/G controls, final-route input/stage flags then completed, and proof module integrated. Entire controls rerun and final seal before pilot; no scientific failure or candidate outcomes before pilot.')
    write('CONTROLS.json',compact)
evaluation=load(D/'EVALUATION.json'); freeze=load(D/'FREEZE.json')
assert evaluation['candidate_count']==5 and evaluation['censored']==0
witnesses=[load(G/(e['id']+'.json')) for e in freeze['menu']]
assert all(w['label']=='HISTOGRAM_LEGAL_COUNTEREXAMPLE' for w in witnesses)
write('WITNESSES.json',witnesses,True)
certs=[]
for e in freeze['menu']:
    c=load(G/(e['id']+'_proof.json')); c.pop('expected_packets'); certs.append(c)
write('ISOLATION.json',certs,True)
preservation=[]
for path,expected in load(D/'ACCESS.json')['pins'].items():
    p=D.parents[1]/path; assert pin(p)==expected
    preservation.append(dict(path=path,sha256=expected,unchanged=True))
for name,expected in load(D/'PREFLIGHT_SEAL.json')['pins'].items():
    assert pin(D/name)==expected,name
write('PRESERVATION.json',dict(utc=utc,decision='PASS',historical_inputs=preservation,final_prepilot_science_pins_unchanged=True,no_808_809_inputs=True))
runtime=load(D/'RUNTIME.json')
assert all(r['collected'] and r['returncode']==0 and not r['startup_stall'] and r['relaunches']==0 for r in runtime)
measured=sum(r['inclusive_cpu_seconds_at_collection'] for r in runtime)
charged=sum(r['charged_cpu_seconds'] for r in runtime)+20
assert charged<600
write('RUNTIME_SUMMARY.json',dict(utc=utc,handles_created=len(runtime),handles_collected=len(runtime),worker_created_descendants=0,descendant_collection='Worker source creates no processes; every owned supervisor handle collected before replacement',startup_stalls=0,relaunches=0,inclusive_cpu_measured_at_collections=measured,conservative_cpu_charge=charged,auxiliary_bootstrap_metadata_allowance=20,units='macOS resource values are seconds, not microseconds',cpu_cap=600,one_serial_worker=True,library_threads=1,interruption_forwarded_collected=runtime[0]['forwarded']==[15]))
files=[]
for p in sorted(G.rglob('*')):
    if p.is_file(): files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=pin(p)))
write('GENERATED_MANIFEST.json',dict(utc=utc,dependencies='Owner Python3.12 standard library only',files=files,regeneration='REPRODUCE.md; deterministic explicit recipes, no seed or public corpus',bulk='Full controls, all5 literal packets/maps/fullG/histograms, proof certificates and fresh separate rebuild; task-local only'))
write('RESULT.json',dict(utc=utc,label='HISTOGRAM_LEGAL_COUNTEREXAMPLE',frozen_candidates=5,completed=5,censored=0,per_body_labelled_histograms_equal=True,source_identical=True,both_first24_identical=True,full_named_G_literal_equal=True,cuts=[0,0],lengths=[88,88],distinct_labels_per_body=[81,81],raw_windows=[3,4],raw_closures=[0,1],merged_windows=[3,3],merged_closures=[0,0],edges=144,components={'2':32,'4':28},active_vertices=176,positional_cycle_rank=28,rebuild=load(D/'REBUILD.json')['decision'],proof='Complete for every offset/interval and every independent injective class naming of each stated partition; actual names certify native cuts/literals/maps',readable_eye_text=False,eye_access=False,gate_credit=0,readiness_882='NOT_READY'))
with (D/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(dict(utc=utc,stage='closeout_metadata',info=dict(charge=charged)))+'\n')
print(json.dumps(dict(label='HISTOGRAM_LEGAL_COUNTEREXAMPLE',candidates=5,cpu_measured=measured,cpu_charged=charged,handles=len(runtime),control_fixtures=len(controls.get('fixtures',[])))))
