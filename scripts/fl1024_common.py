"""Step 1024 puzzle workspace. One serial worker; all elapsed time charged."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/finnish_language_relation_1024_20261104';G=R/'generated'
OLDROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
OLD=OLDROOT/'results/relation_forms_1017_20261104';OG=OLD/'generated'
for n in ['tmp','cache','inputs','outputs','tables','answers','books']:(G/n).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(G/'tmp')
os.environ.update(PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import json,hashlib,datetime,time,subprocess,random,itertools,functools,math,re,collections,resource,unicodedata,shutil
START=datetime.datetime.fromisoformat('2026-11-04T18:49:09+00:00')
L=[98,102,117,101,136,123,118,119,113];OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '};ALPH=ABC
SHAPE=[30,30,30,6,11,6,25,25,25]
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def append(p,x):
 with Path(p).open('a')as f:f.write(canon(x)+'\n')
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(stage,**kw):
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),conservative_machine_seconds=elapsed(),workers=1,**kw);append(R/'CLOCK1024.jsonl',row);print(canon(row),flush=True);return row
def check(cap=60,reserve=1200):assert elapsed()+cap+reserve<12600,'210 conservative machine minutes including20 closeout'
def pattern(x):
 d={};return[d.setdefault(a,len(d))for a in x]
def flatten(x):return sum(x,[])
def split(x):return[list(x[o:o+n])for o,n in zip(OFF,L)]
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,f in TREE:assert x[i][:f]==x[j][:f]and x[i][f]!=x[j][f],(i,j,f)
def records(p):return [json.loads(s)for s in Path(p).read_text().splitlines()]
def nonclock(rows):return [{k:v for k,v in z.items()if not k.endswith('seconds')}for z in rows]
def execute(name,ip,variant='BASE',A=27,cap=None,table=None):
 ip=Path(ip);op=G/'outputs'/f'{name}.jsonl';assert not op.exists(),name
 engine=G/('baseline'if variant=='BASE'else f'engine_{variant}')
 start=time.monotonic();a=resource.getrusage(resource.RUSAGE_CHILDREN)
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(engine),str(table or G/'tables'/f'{A}_M61_A4.actions')]+([] if variant in ['BASE','J'] else [str(ROOT/'results/language_naming_1013_20261104/generated/models'/f'A{A}_order5.bin') if A in [27,30] and variant!='S' else '-']),stdin=fi,stdout=fo,check=True,timeout=(cap or float(ip.read_text().split()[4]))+15)
 cpu=resource.getrusage(resource.RUSAGE_CHILDREN);raw=records(op);s=raw[-1];hs=[h for h in raw if'q'in h];assert s['summary']and s['hits']==len(hs)
 row=dict(s,name=name,variant=variant,A=A,input=str(ip.relative_to(ROOT)),output=str(op.relative_to(ROOT)),input_sha256=sha(ip),output_sha256=sha(op),wall_seconds=time.monotonic()-start,cpu_seconds=cpu.ru_utime+cpu.ru_stime-a.ru_utime-a.ru_stime)
 append(G/'CALLS1024.jsonl',row);print(name,row['status'],row['nodes'],round(row['wall_seconds'],4),flush=True)
 return row,hs
