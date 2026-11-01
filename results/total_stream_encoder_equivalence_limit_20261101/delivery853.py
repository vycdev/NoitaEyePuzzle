"""Post-science administrative checks/pins only. Never executes science."""
import os,sys,signal,faulthandler,json,hashlib,subprocess,runpy,datetime
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[1]
faulthandler.enable();signal.alarm(0)
for t in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(t,0)
os.environ.update(TMPDIR=str(H/'generated/tmp'),XDG_CACHE_HOME=str(H/'generated/cache'))
print('STEP853_DELIVERY_ENTRY '+sys.argv[1],file=sys.stderr,flush=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def digest(b):return hashlib.sha256(b).hexdigest()
def write(n,v):(H/n).write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def frozen():
    pin=json.loads((H/'FROZEN_PINS.json').read_text())
    for f in pin['files']:assert digest((ROOT/f['path']).read_bytes())==f['sha256'],f['path']
    for c in pin['commits'].values():assert digest(c['raw'].encode())==c['raw_sha256']
    return pin
if sys.argv[1]=='checks':
    frozen()
    manifest=json.loads((H/'GENERATED_MANIFEST.json').read_text())
    for name,item in manifest['files'].items():
        b=(H/name).read_bytes();assert len(b)==item['bytes'] and digest(b)==item['sha256'],name
    assert sum(x['bytes'] for x in manifest['files'].values())==manifest['total_bytes']
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    try:runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
    except SystemExit as e:assert not e.code,e
    write('DELIVERY_CHECKS.json',dict(utc=utc(),whitespace='PASS',staged_artifact_budget='PASS',all_frozen_sources='PASS',all_bulk_hashes='PASS',bulk_files=len(manifest['files']),bulk_bytes=manifest['total_bytes'],no_scientific_reconstruction=True))
elif sys.argv[1]=='pin':
    original=git('rev-parse','HEAD').decode().strip();raw=git('cat-file','commit',original)
    paths=git('ls-files','notes/TOTAL_STREAM_ENCODER_EQUIVALENCE_LIMIT_20261101.md','notes/pending/step853_IDEAS_ROWS.md','results/total_stream_encoder_equivalence_limit_20261101').decode().splitlines()
    records=[]
    for name in paths:
        if name.endswith(('DELIVERY_LINEAGE.json','DELIVERY_CHECKS.json')):continue
        b=git('show',original+':'+name)
        records.append(dict(path=name,blob=git('rev-parse',original+':'+name).decode().strip(),sha256=digest(b),bytes=len(b)))
    write('DELIVERY_LINEAGE.json',dict(utc=utc(),original_delivery=original,original_delivery_raw=raw.decode(),original_delivery_raw_sha256=digest(raw),original_freeze=frozen()['commits']['freeze'],files=records,rebase=False))
elif sys.argv[1]=='verify':
    frozen();pin=json.loads((H/'DELIVERY_LINEAGE.json').read_text())
    for f in pin['files']:
        assert digest((ROOT/f['path']).read_bytes())==f['sha256'],f['path']
        assert digest(git('cat-file','blob',f['blob']))==f['sha256']
    assert digest(pin['original_delivery_raw'].encode())==pin['original_delivery_raw_sha256']
    # Exact own commit subjects only; no concurrent science file is opened.
    subjects=['Prove step853 total stream encoder equality boundary before outcomes','Freeze step853 total encoder reduction catalogue controls and complete route','Complete step853 equality impossibility proof and full synthetic routes']
    mapping={}
    for subject in subjects:
        for line in git('log','-30','--format=%H %s').decode().splitlines():
            oid,text=line.split(' ',1)
            if text==subject:mapping[subject]=oid;break
    pin.update(last_verified_utc=utc(),current_own_commits=mapping,all_original_scientific_and_delivery_blobs_unchanged=True)
    pin['rebase']=mapping.get(subjects[1])!=pin['original_freeze']['oid']
    write('DELIVERY_LINEAGE.json',pin)
    print(json.dumps(dict(verified=True,rebase=pin['rebase'],original_delivery=pin['original_delivery'],current=mapping),sort_keys=True))
else:raise SystemExit('unknown delivery mode')
