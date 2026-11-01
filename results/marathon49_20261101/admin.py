"""Owned administrative worker/supervisor. Contains no cipher implementation."""
import sys, os, signal, faulthandler, time, json, hashlib, resource
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
PY = '/Users/vycdev/eyeloop/venv/bin/python'
BEGIN = datetime(2026,11,1,21,39,44,tzinfo=timezone.utc).timestamp()
SCICUT = BEGIN+9000
END = BEGIN+10800
G = ROOT/'generated'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
          'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1')
signal.alarm(0)
for t in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):
    signal.setitimer(t,0)
faulthandler.enable()
print('ENTRY858 '+str(os.getpid())+' '+(sys.argv[1] if len(sys.argv)>1 else ''), flush=True)


def utc():
    return datetime.now(timezone.utc).isoformat().replace('+00:00','Z')


def save(path, value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def append(name, obj):
    with (ROOT/name).open('a') as f:
        f.write(json.dumps(obj,sort_keys=True)+'\n')


def checkpoint(stage, phase, **extra):
    if time.time() >= END:
        raise RuntimeError('HARD_DEADLINE')
    append('CHECKPOINTS.jsonl',dict(stage=stage,phase=phase,utc=utc(),
           awake_seconds=time.time()-BEGIN,**extra))


def cpu(kind):
    r = resource.getrusage(kind)
    return r.ru_utime+r.ru_stime


def owned(stage):
    import subprocess, selectors
    old = []
    if (ROOT/'RUNTIME.jsonl').exists():
        old = [json.loads(x) for x in (ROOT/'RUNTIME.jsonl').read_text().splitlines()]
    if len(old) >= 4 or any(x['stage']==stage for x in old):
        raise RuntimeError('NO_RETRY_OR_UNPAID_OWNED_CHILD')
    checkpoint(stage,'before')
    G.mkdir(exist_ok=True)
    for p in (G/'tmp',G/'cache',G/'logs'):
        p.mkdir(exist_ok=True)
    cc, pc = cpu(resource.RUSAGE_CHILDREN), cpu(resource.RUSAGE_SELF)
    command = [PY,'-I','-S','-B',str(ROOT/'boot754.py'),str(__file__),'child_'+stage]
    p = subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE,cwd=REPO,env=os.environ.copy())
    prefix = b''
    error = None
    try:
        if stage == 'probe':
            sel = selectors.DefaultSelector()
            sel.register(p.stdout,selectors.EVENT_READ)
            until = time.monotonic()+15
            while b'READY858' not in prefix:
                remaining = until-time.monotonic()
                if remaining<=0 or not sel.select(remaining):
                    raise TimeoutError('OWNED_PROBE_READINESS')
                part = os.read(p.stdout.fileno(),4096)
                if not part:
                    raise RuntimeError('OWNED_PROBE_EOF')
                prefix += part
            sel.close()
            p.terminate()
        out, err = p.communicate(timeout=30)
    except BaseException as e:
        error = repr(e)
        p.kill()
        out, err = p.communicate(timeout=15)
    (G/'logs'/f'{stage}.stdout').write_bytes(prefix+out)
    (G/'logs'/f'{stage}.stderr').write_bytes(err)
    measured = cpu(resource.RUSAGE_CHILDREN)-cc
    r = dict(stage=stage,utc=utc(),command=command,collected=True,
             returncode=p.returncode,exception=error,child_cpu_seconds=measured,
             supervisor_cpu_seconds=cpu(resource.RUSAGE_SELF)-pc,
             charged_child_cpu_seconds=30 if error or p.returncode not in (0,23) else measured,
             expected_returncode=23 if stage=='probe' else 0)
    r['pass_gate'] = error is None and p.returncode==r['expected_returncode']
    append('RUNTIME.jsonl',r)
    checkpoint(stage,'after',pass_gate=r['pass_gate'])
    if not r['pass_gate']:
        raise RuntimeError('ADMIN_REQUIRED_STOP '+json.dumps(r))
    print(json.dumps(r,sort_keys=True))


def audit():
    import re
    from check_schedule import check
    receipt = check(ROOT/'SCHEDULE.json')
    # Literal bounded note inventory only; no results/scratch/raw/truth traversal.
    inventory = sorted(set((REPO/'notes').glob('MARATHON*.md')) |
                       set((REPO/'notes').glob('IDEA_MARATHON*.md')) |
                       set((REPO/'notes').glob('RAPID_FIRE_MARATHON*.md')))
    if len(inventory)>136:
        raise RuntimeError('ROLE_INVENTORY_BOUND')
    roles = ['permutation-character theorist','finite-geometry coordinatization theorist',
             'matroid base-exchange theorist','universal-algebra term-identity theorist']
    role_hits = {k:[] for k in roles}
    inventories = []
    total = 0
    for p in inventory:
        if p.name == 'MARATHON49_20261101.md':
            continue
        b = p.read_bytes()
        total += len(b)
        if total>104857600:
            raise RuntimeError('ADMIN_READ_CAP')
        text = b.decode().lower()
        inventories.append(dict(path=str(p.relative_to(REPO)),bytes=len(b)))
        for role in roles:
            if role in text:
                role_hits[role].append(str(p.relative_to(REPO)))
    paths = ['AGENTS.md','notes/IDEAS.md','data/research-map.json',
             'notes/DECK_DISCREPANCY.md','notes/ISOMORPH_PRESERVATION_THEORY_20261029.md',
             'notes/SINGLE_REGISTER_COMMUTATION_20261030.md',
             'notes/MARATHON7_FINGERPRINT_20261029.md','notes/MARATHON9_20261029.md',
             'notes/MARATHON13_20261029.md','notes/MARATHON15_20261029.md',
             'notes/MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030.md',
             'notes/MARATHON30_NONDECK_MACHINES_20261030.md']
    paths += [f'notes/MARATHON{n}_20261101.md' for n in range(43,49)]
    paths += ['notes/PASSIVE_ADDITIVE_MEMBERSHIP_20261101.md',
              'notes/DIFFERENTIAL_SUBSTRING_CANDIDATES_20261101.md',
              'results/prefix_acceptance_normalizer_20261101/boot754.py',
              'results/marathon48_20261101/PROTOCOL.md',
              'results/marathon48_20261101/run.py',
              'scripts/check_artifact_budget.py']
    pins = []
    for name in paths:
        b = (REPO/name).read_bytes()
        total += len(b)
        if total>104857600:
            raise RuntimeError('ADMIN_READ_CAP')
        pins.append(dict(path=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    bootstrap = (ROOT/'boot754.py').read_bytes()
    original = (REPO/'results/prefix_acceptance_normalizer_20261101/boot754.py').read_bytes()
    if bootstrap != original:
        raise RuntimeError('CHANGED_754_BOOTSTRAP')
    if any(role_hits.values()):
        raise RuntimeError('REUSED_EXACT_ROLE_NAME')
    receipt.update(utc=utc(),awake_seconds=time.time()-BEGIN,
                   first35minute_selection_pass=time.time()-BEGIN<2100,
                   inventory= inventories, role_hits=role_hits,
                   admin_input_bytes=total, input_pins=pins,
                   scientific_rows_constructed=0,
                   bootstrap_sha256=hashlib.sha256(bootstrap).hexdigest(),
                   no_scientific_imports=True)
    if not receipt['first35minute_selection_pass']:
        raise RuntimeError('IDEATION_DEADLINE')
    save(ROOT/'STATIC_REVIEW.json',receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k not in ('inventory','input_pins')},sort_keys=True))


mode = sys.argv[1]
if mode.startswith('child_'):
    resource.setrlimit(resource.RLIMIT_CPU,(30,30))
if mode == 'child_probe':
    def stop(signum, frame):
        print('COLLECTABLE858_SIGTERM',flush=True)
        raise SystemExit(23)
    signal.signal(signal.SIGTERM,stop)
    print('READY858',flush=True)
    signal.pause()
elif mode == 'child_audit':
    audit()
elif mode in ('probe','audit'):
    owned(mode)
elif mode == 'precheck':
    checkpoint(mode,'before')
    from check_schedule import check
    r = check(ROOT/'SCHEDULE.json')
    # Check the rejection boundary on copies in memory, never amend the schedule.
    s = json.loads((ROOT/'SCHEDULE.json').read_text())
    trials = [('omitted_reserves','eight_ADDITIONAL_unused_per_screen',None),
              ('false_scientific_pass','scientific_budget_certificate','PASS'),
              ('false_authorization','scientific_authorization',True)]
    results = []
    for label,key,value in trials:
        trial = dict(s)
        if value is None:
            del trial[key]
        else:
            trial[key] = value
        p = G/(label+'.json')
        p.parent.mkdir(exist_ok=True)
        save(p,trial)
        try:
            check(p)
        except ValueError as e:
            results.append(dict(fault=label,rejected=True,reason=str(e)))
        else:
            raise RuntimeError('ADMIN_FALSE_PASS '+label)
    save(ROOT/'ADMIN_ARITHMETIC.json',dict(utc=utc(),result=r,administrative_faults=results,
         physical_control_credit=0,scientific_accounting_credit=0))
    checkpoint(mode,'after',pass_gate=True)
    print(json.dumps(r,sort_keys=True))
elif mode == 'finalize':
    checkpoint(mode,'before')
    runtime = [json.loads(x) for x in (ROOT/'RUNTIME.jsonl').read_text().splitlines()]
    r = dict(status='CATALOGUE_ONLY_PARTIAL_NEWNESS_SHORTFALL',utc=utc(),
             start_utc='2026-11-01T21:39:44Z',awake_seconds=time.time()-BEGIN,
             proposals=12,new=2,unresolved=3,extensions=7,minimum_new=6,
             selected=0,completed_screens=0,physical_pilots=0,physical_mutants=0,
             main_catalogues=0,scientific_occurrences=0,scientific_coordinates=0,
             scientific_budget_certificate='NOT_REACHED_NO_SELECTION',
             owned_children=len(runtime),collected=sum(x['collected'] for x in runtime),
             measured_child_cpu_seconds=sum(x['child_cpu_seconds'] for x in runtime),
             measured_supervisor_stage_cpu_seconds=sum(x['supervisor_cpu_seconds'] for x in runtime),
             fixed_unmetered_inclusive_cpu_provision=700,
             conservative_inclusive_cpu_seconds=700+sum(x['charged_child_cpu_seconds']+
                           x['supervisor_cpu_seconds'] for x in runtime),
             inclusive_prospective_admin_cpu_ceiling=850,
             science_freeze=None,eye_read_hash_reconstruction_fit=False,
             readable_eye_text=False,cadence='COMPLETED852/NEXT_DUE857_UNCHANGED')
    if not all(x['pass_gate'] for x in runtime):
        r['status']='CATALOGUE_ONLY_PARTIAL_ADMIN_FAILURE_RETAINED'
    save(ROOT/'RESULTS.json',r)
    manifest = []
    for p in sorted(G.rglob('*')):
        if p.is_file():
            b = p.read_bytes()
            manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    save(ROOT/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest)))
    checkpoint(mode,'after',pass_gate=True)
    print(json.dumps(r,sort_keys=True))
else:
    raise SystemExit('UNKNOWN_ADMIN_MODE')
