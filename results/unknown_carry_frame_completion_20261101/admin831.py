print('ENTRY831_ADMIN',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os,sys,json,hashlib,subprocess,datetime,resource,ast
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
sys.path.insert(0,str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
from transfer831 import canonical,digest

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(path,obj):(D/path).write_bytes(canonical(obj))
def git(*a):return subprocess.check_output(['git','-c','core.preloadIndex=false','-c','pack.threads=1','-c','gc.auto=0','-c','maintenance.auto=false',*a],cwd=ROOT)
def checkpoint(stage,**kw):
    with (D/'CHECKPOINTS.jsonl').open('ab') as f:f.write(canonical(dict(stage=stage,utc=utc(),**kw)))
def records():return [json.loads(x) for x in (D/'generated/RUNTIME.jsonl').read_text().splitlines()]
def charge():
    r=records();return 120+2*len(r)+sum(x['inclusive_cpu_s'] for x in r)
def pins():
    commit=git('rev-parse','HEAD').decode().strip();raw=git('cat-file','commit',commit)
    (D/'ORIGINAL_FREEZE_COMMIT.txt').write_text(commit+'\n');(D/'ORIGINAL_FREEZE_OBJECT.txt').write_bytes(raw)
    sources=[*D.glob('*.py'),D/'PROOFS.md',D/'PROTOCOL.md',D/'REPRODUCE.md',D/'START.json']
    sources += [ROOT/'results/restricted_frame_completion_20261101'/s for s in ('common828.py','model828.py','oracle828.py')]
    sources += [ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py']
    p={}
    for path in sources:
        rel=str(path.relative_to(ROOT));data=path.read_bytes();blob=git('rev-parse',commit+':'+rel).decode().strip()
        assert git('cat-file','blob',blob)==data
        p[rel]=dict(bytes=len(data),sha256=digest(data),git_blob=blob)
    save('FROZEN_PINS.json',dict(original_freeze=commit,files=p,utc=utc()))
    checkpoint('freeze_pinned',commit=commit)
def verify_pins():
    obj=json.loads((D/'FROZEN_PINS.json').read_bytes());raw=(D/'ORIGINAL_FREEZE_OBJECT.txt').read_bytes()
    assert hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==obj['original_freeze']
    for rel,p in obj['files'].items():
        data=(ROOT/rel).read_bytes();assert len(data)==p['bytes'] and digest(data)==p['sha256']
        assert git('hash-object','--',rel).decode().strip()==p['git_blob']
    return obj['original_freeze']
def gate():
    checkpoint('before_budget_gate');verify_pins();r=records()
    assert json.loads((D/'CONTROLS.json').read_bytes())['status']=='PASS'
    assert json.loads((D/'PILOT.json').read_bytes())['status']=='PASS'
    p=[x for x in r if x['label'] in ('pilotA','pilotB')];assert len(p)==2
    forecast=charge()+2*(2*max(x['inclusive_cpu_s'] for x in p)+80)
    wallforecast=2*(2*max(x['owned'][0]['wall_s'] for x in p)+80)
    left=(datetime.datetime.fromisoformat('2026-11-01T16:19:38+00:00')-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
    assert forecast<600 and wallforecast<left
    save('BUDGET_GATE.json',dict(status='PASS',utc=utc(),charged_so_far_s=charge(),factor2_cpu_forecast_s=forecast,
        factor2_wall_forecast_s=wallforecast,science_wall_left_s=left))
    checkpoint('budget_gate_pass',forecast=forecast)
def final():
    checkpoint('before_final');freeze=verify_pins();assert json.loads((D/'REBUILD.json').read_bytes())['status']=='PASS'
    names=('pilotA','pilotB','mainA','rebuildB');receipts={n:json.loads((D/'generated'/f'{n}_receipt.json').read_bytes()) for n in names}
    for n,x in receipts.items():assert x['queries']==10465 and x['oracle_queries']==10453 and x['oracle_emissions']==1264
    c=json.loads((D/'CONTROLS.json').read_bytes())
    # Report mutations are separately charged. Reading an already sealed consumer row
    # performs no new count query; independent physical rank checks are arithmetic.
    queries=sum(x['queries']+x['oracle_queries']+x['local_calls']+84 for x in receipts.values())
    queries+=c['global_queries']+c['local_calls']+c['extra_report_rows']
    assert queries<=94844 and charge()<600
    rr=records();save('SCIENCE_FINAL.json',dict(status='EXACT_COMPLETION_COMPLETE',utc=utc(),original_freeze=freeze,
        catalogues=4,rows_per_catalogue=10465,tiny_queries=10453,tiny_groups=[211,247,125],fixtures=8,native=4,
        tiny_supported=receipts['mainA']['tiny_supported'],tiny_zeros=receipts['mainA']['tiny_zeros'],tiny_count_sum=receipts['mainA']['count_sum'],
        inclusive_physical_queries=queries,physical_query_bound=94844,
        local_calls=sum(x['local_calls'] for x in receipts.values())+c['local_calls'],
        global_queries=4*10465+c['global_queries'],oracle_count_lookups=4*10453,
        oracle_emissions=4*1264,full_permutation_scans=sum(x['full_permutations_scanned'] for x in receipts.values()),
        native_independent_check_charge=4*84,report_mutation_rows=c['extra_report_rows'],
        catalogue_frame_checks=sum(x['witness_frame_checks'] for x in receipts.values()),
        native_rows=receipts['mainA']['native_rows']))
    save('RUNTIME_SUMMARY.json',dict(utc=utc(),supervised_cpu_s=sum(x['inclusive_cpu_s'] for x in rr),
        conservatively_charged_cpu_s=charge(),administration_allowance_s=120,launch_allowance_s=2*len(rr),
        launches=len(rr),collected=sum(len(x['owned']) for x in rr),relaunches=sum(x['relaunches'] for x in rr),
        startup_stalls=sum(y['startup_stall'] for x in rr for y in x['owned']),
        worker_descendants=0,all_collected=all(y['collected'] for x in rr for y in x['owned'])))
    manifest={str(p.relative_to(D)):dict(bytes=p.stat().st_size,sha256=digest(p.read_bytes())) for p in sorted((D/'generated').rglob('*')) if p.is_file()}
    save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest.values())))
    checkpoint('final_complete',queries=queries,charged_cpu=charge())
mode=sys.argv[1];checkpoint('before_admin_'+mode)
if mode=='static':
    for p in D.glob('*.py'):ast.parse(p.read_text(),str(p))
    checkpoint('static_complete')
elif mode=='pins':pins()
elif mode=='gate':gate()
elif mode=='final':final()
else:raise ValueError(mode)
