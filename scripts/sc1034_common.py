"""Task-owned, serial Noita puzzle census IO. No historical module side effects."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/skeleton_census_1034_20261105';G=R/'generated'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(G/'tmp')
os.environ.update(PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import json,hashlib,datetime,time,subprocess,random,itertools,functools,math,re,collections,resource,unicodedata,shutil,ast
START=datetime.datetime.fromisoformat(os.environ.get('SC1034_START_UTC','2026-11-04T23:06:50+00:00'))
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '};ALPH=ABC
OLD=ROOT/'results/skeleton_fields_1028_20261104';OG=OLD/'generated'
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def append(p,x):
 with Path(p).open('a')as f:f.write(canon(x)+'\n')
def pin(p):
 p=Path(p);return dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),charged_machine_seconds=elapsed(),numerical_workers=1,**kw);append(R/'CLOCK1034.jsonl',row);print(canon(row),flush=True);return row
def check(extra=0,deadline=10800):assert elapsed()+extra<min(deadline,10800),'stage/research limit;20 minutes closeout reserved in200'
def flatten(x):return sum(x,[])
def split(x):return[list(x[o:o+n])for o,n in zip(OFF,L)]
def validate_framing(x):
 assert list(map(len,x))==L
 for i in range(9):
  for j in range(i+1,9):
   f=24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5
   assert x[i][:f]==x[j][:f]and x[i][f]!=x[j][f],(i,j,f)
def records(p):return[json.loads(s)for s in Path(p).read_text().splitlines()]
def definitions(path,names,ctx):
 tree=ast.parse(Path(path).read_text());nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 assert{n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ctx)
def packet(ct,e,A,N=83,cap=60,mode=0,fault=0,fixed=None,domains=None,rt=28):
 return dict(N=N,A=A,ct=ct,known=e['known'],ties=e.get('ties',[]),unequal_fields=e.get('unequal_fields',[]),cap=cap,mode=mode,fault=fault,fixed=fixed or[-1]*N,domains=domains or[list(range(A)),list(range(A)),[0],[0]],rt=rt)
def encode(p):
 z=[p['N'],p['A'],len(p['ct']),p['A'],p['cap'],1000000,p.get('mode',0),p.get('fault',0),-1,p.get('rt',28)]
 for d in p['domains']:z +=[len(d),*d]
 z+=p['fixed']
 for c,k in zip(p['ct'],p['known']):z +=[len(c),len(k),*c,*k]
 for key in ['ties','unequal_fields']:z +=[len(p[key])]+sum(p[key],[])
 return ' '.join(map(str,z))+'\n'
def call(name,p):
 ip=G/'inputs'/f'{name}.in';op=G/'outputs'/f'{name}.jsonl';assert not ip.exists()and not op.exists(),name
 ip.write_text(encode(p));start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 table=G/'tables'/('reduced_A4.actions'if p['N']==6 else f'{p["A"]}_M61_A4.actions')
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'root_engine'),str(table),'-'],stdin=fi,stdout=fo,check=True,timeout=p['cap']+15)
 rows=records(op);assert len(rows)==1;summary=rows[0];assert summary['hits']==summary['branches']==summary['language_evaluations']==0
 after=resource.getrusage(resource.RUSAGE_CHILDREN);row=dict(name=name,input=pin(ip),output=pin(op),summary=summary,wall_seconds=time.monotonic()-start,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime)
 append(G/'CALLS1034.jsonl',row);return row
def receipt(x):
 """Compact call reference; per-root arrays remain in authenticated bulk output."""
 return dict(x,summary={**{k:v for k,v in x['summary'].items()if k not in['first_contradictions','survivor_ids']},'survivor_count':len(x['summary']['survivor_ids']),'dead_root_count':len(x['summary']['first_contradictions'])})
