import os,time,json,pathlib,subprocess,sys,hashlib
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
from run616 import P,R,G,audit,rebuild,jobs as make_jobs
which=sys.argv[1] if len(sys.argv)>1 else 'replay'
if which not in ('pilot','main','replay'):raise ValueError(which)
G.mkdir(exist_ok=True);(G/'tmp').mkdir(exist_ok=True);(G/'cache').mkdir(exist_ok=True)
out=G/('regenerate_'+which);out.mkdir(exist_ok=False)
jobfile=G/(which+'.jobs.json')
if jobfile.exists():js=json.loads(jobfile.read_text())
elif which in ('pilot','main'):js=make_jobs(*( (616000000,8,'pilot') if which=='pilot' else (616100000,64,'main') ))
else:
 main=make_jobs(616100000,64,'main');ts=[]
 for l in ('en','fi'):ts+=sorted({x['trial'] for x in main if (x['trial']%9<3)==(l=='en')})[:4]
 js=[x for x in main if x['trial'] in ts]
path=out/'packets.jsonl';jobs=out/'jobs.json';jobs.write_text(json.dumps(js));env=os.environ.copy();env.update(EDIT_NAMESPACE='523000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(R))
with (out/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(jobs),str(path),str(time.time()+10800)],cwd=R,env=env,stderr=f,check=True)
a=[json.loads(x) for x in path.read_text().splitlines()];source=G/(which+'.jsonl');b=[json.loads(x) for x in source.read_text().splitlines()] if source.exists() else None
if b is not None:assert a==b
else:
 manifest=json.loads((P/'GENERATED_MANIFEST.json').read_text());entry=next(x for x in manifest['files'] if x['path']=='generated/'+which+'.jsonl');raw=path.read_bytes();assert len(raw)==entry['bytes'] and hashlib.sha256(raw).hexdigest()==entry['sha256']
rows,chars=audit(a,js,out/'audit');base=json.loads((P/('PILOT_ROWS.json' if which=='pilot' else 'ROWS.json')).read_text());expected={(x['trial'],x['id']):x for x in base};assert all(x==expected[x['trial'],x['id']] for x in rows)
if which=='main':
 t=rebuild(P/'ROWS.json',out/'tables.json',out/'report.md');assert t==json.loads((P/'TABLES.json').read_text())
print(json.dumps({'status':'PASS','kind':which,'carriers':len(a),'physical_characters':chars}))
