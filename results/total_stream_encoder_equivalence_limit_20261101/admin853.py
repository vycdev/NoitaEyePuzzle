"""Administrative pins, static checks and terminal manifest; no simulations."""
import sys,os,signal,faulthandler,subprocess,json,hashlib,datetime,ast
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parents[1]
sys.path.insert(0,str(H));faulthandler.enable();signal.alarm(0)
for t in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(t,0)
os.environ.update(TMPDIR=str(H/'generated/tmp'),XDG_CACHE_HOME=str(H/'generated/cache'))
print('STEP853_ADMIN_ENTRY '+sys.argv[1],file=sys.stderr,flush=True)
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT)
def sha(b):return hashlib.sha256(b).hexdigest()
def write(n,x):(H/n).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
if sys.argv[1]=='pin':
    for p in H.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
    freeze=git('rev-parse','HEAD').decode().strip();paper='5dac9349'
    paths=[str(p.relative_to(ROOT)) for p in H.iterdir() if p.is_file()]
    paths += ['results/prefix_acceptance_normalizer_20261101/boot754.py']
    pins=[]
    for p in sorted(paths):
        b=git('show',freeze+':'+p);assert b==(ROOT/p).read_bytes()
        pins.append(dict(path=p,blob=git('rev-parse',freeze+':'+p).decode().strip(),sha256=sha(b),bytes=len(b)))
    commits={}
    for name,rev in [('paper',paper),('freeze',freeze)]:
        oid=git('rev-parse',rev).decode().strip();raw=git('cat-file','commit',oid)
        commits[name]=dict(oid=oid,utc=git('show','-s','--format=%cI',oid).decode().strip(),raw=raw.decode(),raw_sha256=sha(raw))
    write('FROZEN_PINS.json',dict(recorded_utc=utc(),commits=commits,files=pins,static_syntax='PASS before any science',bootstrap_unchanged=True))
elif sys.argv[1]=='finish':
    pins=json.loads((H/'FROZEN_PINS.json').read_text())
    for p in pins['files']:
        assert sha((ROOT/p['path']).read_bytes())==p['sha256'],p['path']
        assert sha(git('cat-file','blob',p['blob']))==p['sha256']
    for c in pins['commits'].values():assert sha(c['raw'].encode())==c['raw_sha256']
    manifest={str(p.relative_to(H)):dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted((H/'generated').rglob('*')) if p.is_file()}
    write('GENERATED_MANIFEST.json',dict(utc=utc(),files=manifest,total_bytes=sum(x['bytes'] for x in manifest.values())))
    import decl853 as D
    spent=json.loads((H/'CONTROLS.json').read_text())['meter']
    for name in ('cold-a','cold-b','mutant-suppress','mutant-collision','main-a','main-b'):
        seal=json.loads((H/(name.upper()+'.json')).read_text())
        for k,v in seal['meter'].items():spent[k]+=v
    inclusive={k:spent[k]+D.ADMIN[k] for k in spent}
    with_spares={k:inclusive[k]+8*D.ROUTE[k] for k in spent}
    for x in (inclusive,with_spares):
        for k,v in x.items():assert v<=D.CAP[k],(k,v)
    runtime=json.loads((H/'RUNTIME.json').read_text());assert runtime['conservative_inclusive_cpu']<600 and runtime['children']==runtime['collected'] and not json.loads((H/'FAILURES.json').read_text())
    write('ACCOUNTING.json',dict(utc=utc(),six_actual_routes=True,eight_spare_equivalents_unused=True,science=spent,inclusive_with_full_admin_allowance=inclusive,plus_eight_spares=with_spares,caps=D.CAP,runtime=runtime,frozen_source_bytes_verified=True,bulk_manifest_files=len(manifest),bulk_manifest_bytes=sum(x['bytes'] for x in manifest.values())))
    print(json.dumps(dict(accounting=inclusive,runtime=runtime,bulk_bytes=sum(x['bytes'] for x in manifest.values())),sort_keys=True))
else:raise SystemExit('unknown administrative mode')
