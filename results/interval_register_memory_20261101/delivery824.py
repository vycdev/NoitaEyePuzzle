print('DELIVERY_ENTRY824',flush=True)
import faulthandler,signal,sys,os,time,json,hashlib,subprocess,resource
faulthandler.enable();signal.alarm(0)
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
os.environ.update(TMPDIR=str(HERE/'generated/tmp'),XDG_CACHE_HOME=str(HERE/'generated/cache'))
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
sys.path.insert(0,str(HERE));import wire824 as W
PY='/Users/vycdev/eyeloop/venv/bin/python';BOOT=ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'
mode=sys.argv[1]
if mode=='summary':
    rr=json.loads((HERE/'RUNTIME.json').read_text());final=json.loads((HERE/'FINAL.json').read_text())
    measured=sum(x['child_cpu']+x['supervisor_cpu'] for x in rr)
    frozen=['PROOF.md','PROTOCOL.json','REPRODUCE.md','wire824.py','primary824.py','observer824.py','worker824.py','runner824.py']
    pins={}
    for name in frozen:
        f=HERE/name;relative=str(f.relative_to(ROOT))
        original=subprocess.check_output(['git','show','d4a25e5e:'+relative],cwd=ROOT)
        now=f.read_bytes()
        if original!=now:raise RuntimeError('FROZEN_SOURCE_CHANGED:'+name)
        pins[name]={'sha256':hashlib.sha256(now).hexdigest(),'bytes':len(now),'original_freeze_equal':True}
    controls=json.loads((HERE/'CONTROLS.json').read_text())
    commit_body=subprocess.check_output(['git','cat-file','commit','d4a25e5e'],cwd=ROOT)
    commit_hash=hashlib.sha1(b'commit '+str(len(commit_body)).encode()+b'\0'+commit_body).hexdigest()
    if not commit_hash.startswith('d4a25e5e'):raise RuntimeError('FREEZE_COMMIT_HASH')
    data=dict(status=final['decision']['status'],UTC=W.utc(),original_freeze='d4a25e5e',original_freeze_UTC='2026-11-01 12:19:21 UTC',
      original_freeze_full_hash=commit_hash,original_freeze_commit_body=commit_body.decode(),
      original_freeze_provenance='preserve this original ID/UTC and equal source pins through any concurrent rebase',
      frozen_sources=pins,bootstrap={'path':str(BOOT),'sha256':hashlib.sha256(BOOT.read_bytes()).hexdigest(),'unchanged':True},
      supervised_CPU=measured,preparation_CPU_charge=60,delivery_CPU_reserve=90,conservative_inclusive_CPU=measured+150,
      CPU_cap=600,physical_rows=sum(x['physical_rows'] for x in rr),physical_row_bound=90000,physical_row_cap=100000,
      full_catalogues=4,rows_per_catalogue=17683,children_started=len(rr),children_collected=sum(x['collected'] for x in rr),
      live_own_children=0,descendants_beyond_direct_worker=0,failed_scientific_attempts=0,expected_interruption_returncodes=[-15],
      startup_stalls=sum(x['startup_stall'] for x in rr),relaunches=0,repairs=0,missing=0,capped=0,
      controls={'isolated_faults':16,'routes':len(controls),'all_expected':all(x['expected']==x['consumer']['status'] for x in controls),'pilot_cold_faults':4,'main_repeated_cold_faults':4},
      comparison=final['byte_equal'],comparison_bytes=final['bytes'],statistics=final['summary']['statistics'],
      bulk_total_bytes=sum(z['bytes'] for x in json.loads((HERE/'BULK_MANIFEST.json').read_text()).values() for z in x.values()),
      regeneration='REPRODUCE.md; four whole catalogues only; no native a27/a30 enumeration',
      delivery_accounting='90CPU reserve covers all documentary reads/writes, map/tests, artifact check, Git commit/rebase/push and final receipts; measured command subset in DELIVERY_CHECKS.json; preparation60CPU covers prior non-worker tasks',
      preserved='821 capped42..52;822 PILOT_TOO_SLOW;823 native aggregate NOT_RUN/carried stationary reward and histogram UNKNOWN;98%+proven-equivalence gate unchanged/unused',
      eye_text=False,eye_access=False,family_points=0,actual_recovered_bits=0,unknown_key_recovery_credit=0)
    if data['conservative_inclusive_CPU']>=600:raise RuntimeError('CPU_CAP')
    W.save(HERE/'DELIVERY.json',data)
    print(W.dump({k:data[k] for k in ['supervised_CPU','conservative_inclusive_CPU','physical_rows','children_collected','bulk_total_bytes']}))
elif mode in ['map','tests','budget']:
    cmds={'map':[PY,'-I','-S','-B',str(BOOT),str(ROOT/'scripts/build_research_map.py')],
          'tests':['node',str(ROOT/'tests/test_research_map.cjs')],
          'budget':[PY,'-I','-S','-B',str(BOOT),str(ROOT/'scripts/check_artifact_budget.py')]}
    ledger=HERE/'DELIVERY_CHECKS.json';records=json.loads(ledger.read_text()) if ledger.exists() else []
    start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
    child=subprocess.Popen(cmds[mode],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    def forward(sig,frame):
        if child.poll() is None:child.send_signal(sig)
    signal.signal(signal.SIGTERM,forward);signal.signal(signal.SIGINT,forward)
    try:out,err=child.communicate(timeout=60)
    except subprocess.TimeoutExpired:
        child.terminate()
        try:out,err=child.communicate(timeout=10)
        except subprocess.TimeoutExpired:child.kill();out,err=child.communicate()
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    record=dict(mode=mode,collected=True,returncode=child.returncode,CPU=after.ru_utime-before.ru_utime+after.ru_stime-before.ru_stime,wall=time.monotonic()-start,stdout=out,stderr=err,UTC=W.utc())
    records.append(record);W.save(ledger,records);print(W.dump(record))
    raise SystemExit(child.returncode)
else:raise ValueError(mode)
