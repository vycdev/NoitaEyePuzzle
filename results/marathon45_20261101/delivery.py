print('M45_DELIVERY_ENTRY', flush=True)
import faulthandler, signal, os, sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent; ROOT=BASE.parents[1]; GEN=BASE/'generated'
for k in ('TMPDIR','TEMP','TMP'): os.environ[k]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache'); os.environ['NOITA_DATA_ROOT']=str(GEN/'unused')
import subprocess, json, hashlib, time, datetime, resource, io, contextlib, runpy
T0=time.process_time(); R0=resource.getrusage(resource.RUSAGE_CHILDREN); W0=time.monotonic(); HANDLES=[]
OriginalPopen=subprocess.Popen
class OwnedPopen(OriginalPopen):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw); HANDLES.append(self)
subprocess.Popen=OwnedPopen

def wire(x): return json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n'
def put(p,x): p.write_bytes(wire(x))
def read(p): return json.loads(p.read_bytes())
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def pin(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def git(*args): return subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false','-c','pack.threads=1',*args],cwd=ROOT,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout

def verify_pins():
    p=read(BASE/'FROZEN_PINS.json')
    for name,expected in p['repaired_sources'].items(): assert pin(BASE/name)==expected
    for dirname in ('controls/A','controls/B','controls_v2/A','controls_v2/B','pilot_A','pilot_B','main_A','main_B'):
        root=GEN/dirname
        for name,expected in read(root/'SEAL.json').items(): assert pin(root/name)==expected
    return dict(frozen_sources='PASS',eight_complete_output_seals='PASS')

def prepare():
    freezes={}
    for short,label in (('65d0ef32','original'),('6cd3801d','repair')):
        full=git('rev-parse',short).decode().strip(); raw=git('cat-file','commit',full)
        target=BASE/('FREEZE_'+label.upper()+'.txt'); target.write_bytes(raw)
        freezes[label]=dict(id=full,raw_commit_file=target.name,**pin(target))
    names=['.gitignore','PROTOCOL.md','PROOFS.md','science.py','supervise.py']
    for name in names:
        historical=git('show',freezes['repair']['id']+':results/marathon45_20261101/'+name)
        assert historical==(BASE/name).read_bytes()
    put(BASE/'FROZEN_PINS.json',dict(freezes=freezes,repaired_sources={name:pin(BASE/name) for name in names},original_sources_retained=['generated/science_precontrol_repair.py','generated/supervise_precontrol_repair.py'],repair_before_pilot=True))
    for dirname,target,qualification in (('controls','CONTROLS_ORIGINAL.json','NUMERICAL_PASS_ONLY; CONTROL_ROUTE_ORDER; no final-consumer sensitivity credit'),('controls_v2','CONTROLS.json','PASS after pre-pilot Git-resealed route repair')):
        obj=read(GEN/dirname/'CONTROLS.json'); obj['qualification']=qualification; put(BASE/target,obj)
    a=read(GEN/'main_A/OBJECT.json'); summary=a['summary']
    compact_s2={k:{key:value for key,value in v.items() if key!='matrix'} for k,v in summary['S2'].items()}
    rows=a['rows']; counts={}
    for s in (1,2):
        rr=[r for r in rows if r['spec']['screen']==s]
        counts['S'+str(s)]=dict(rows=len(rr),wire_symbols=sum(len(r['output']) for r in rr),empty=sum(not r['output'] for r in rr),native83_rows=sum(r['spec']['n']==83 for r in rr))
    matrix_cells=sum(len(v['matrix'])**2 for v in summary['S2'].values())
    zero_cells=sum(x==0 for v in summary['S2'].values() for row in v['matrix'] for x in row)
    result=dict(status=read(GEN/'main_A/DECISION.json'),S1=summary['S1'],S2=compact_s2,per_catalogue=counts,catalogues_inclusive=8,physical_rows=80256,source_body_roundtrips=8*3344,encodes_inclusive=2*8*3344,audits_inclusive=8*3344,empty_body_executions=8*sum(not r['output'] for r in rows),matrix_cells_per_catalogue=matrix_cells,zero_matrix_cells_per_catalogue=zero_cells,protected_crossarm_pairs_per_catalogue=1088,native83_literal_recipes=6,readable_Eye_text=False,Eye_access=False,broader_parent_family_nonalias='ALIAS_UNKNOWN')
    put(BASE/'SCIENCE_FINAL.json',result)
    files={str(p.relative_to(BASE)):pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()}
    put(BASE/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(v['bytes'] for v in files.values()),count=len(files),scope='Only this task generated directory; no historical input hashed'))
    print(json.dumps(dict(counts=counts,matrix_cells=matrix_cells,zero_cells=zero_cells,S1events={k:{q:v[q] for q in ('first_different','second_equal','third_equal','joint')} for k,v in summary['S1'].items()},generated_bytes=sum(v['bytes'] for v in files.values()))),flush=True)

def check(write=True):
    validation=verify_pins(); output=io.StringIO(); code=0
    with contextlib.redirect_stdout(output):
        try: runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
        except SystemExit as e: code=e.code or 0
    print(output.getvalue(),end='',flush=True); assert code==0
    if write: put(BASE/'DELIVERY_CHECKS.json',dict(utc=now(),artifact_budget='PASS',stdout=output.getvalue(),**validation,no_map_build=True))

def account(mode):
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    event=dict(mode=mode,utc=now(),self_cpu=time.process_time()-T0,child_cpu=r.ru_utime+r.ru_stime-R0.ru_utime-R0.ru_stime,wall_seconds=time.monotonic()-W0,own_children=len(HANDLES),collected=sum(p.returncode is not None for p in HANDLES))
    assert event['collected']==event['own_children']
    with (BASE/'DELIVERY_RUNTIME.jsonl').open('a') as f: f.write(wire(event).decode())
    events=[json.loads(x) for x in (BASE/'DELIVERY_RUNTIME.jsonl').read_text().splitlines()]
    old=read(BASE/'RUNTIME_SUMMARY.json'); old['administration_measured_cpu']=sum(e['self_cpu']+e['child_cpu'] for e in events)
    old['administrative_children']=sum(e['own_children'] for e in events); old['administrative_children_collected']=sum(e['collected'] for e in events)
    old['conservative_inclusive_cpu']=old['measured_supervised_cpu']+200+old['launch_tail_charge']+old['administration_measured_cpu']; old['utc']=now()
    assert old['conservative_inclusive_cpu']<600
    put(BASE/'RUNTIME_SUMMARY.json',old)
    with (BASE/'CHECKPOINTS.jsonl').open('a') as f: f.write(wire(dict(stage='delivery_'+mode,utc=now(),charged_cpu=old['conservative_inclusive_cpu'])).decode())
    print(json.dumps(old),flush=True)

mode=sys.argv[1]
if mode=='prepare': prepare()
elif mode=='check': check()
elif mode=='verify': check(False)
else: raise ValueError(mode)
if mode!='verify': account(mode)
