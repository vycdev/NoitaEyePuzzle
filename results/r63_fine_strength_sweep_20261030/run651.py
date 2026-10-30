import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import datetime,time,json,pathlib,subprocess,sys,hashlib,collections
from reducers651 import measure,supports
from report651 import report,markdown,ARMS
from audit651 import inspect
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';C=G/'closure'; ROOT=D.parents[1];START=datetime.datetime.fromisoformat('2026-10-30T10:20:35+00:00');CAP=7200;RESERVE=1200

def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();record={'stage':stage,'utc':now.isoformat(),'awake_charged_seconds':elapsed,'remaining_seconds':CAP-elapsed};print(json.dumps(record),flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
 if elapsed>=CAP-RESERVE:raise TimeoutError(stage)
 return elapsed

def balanced(base,n):
 x=[[],[]]
 while min(map(len,x))<n//2:
  z=int(base%9>=3)
  if len(x[z])<n//2:x[z].append(base)
  base+=1
 return [k for pair in zip(*x) for k in pair]

def node(script,*args):
 env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(C/'generated/tmp'),XDG_CACHE_HOME=str(C/'generated/cache'),EDIT_NAMESPACE='651000000',NOITA_DATA_ROOT=str(C/'generated/public'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(C/script),*map(str,args)],cwd=ROOT,env=env,check=True,timeout=max(1,CAP-RESERVE-clock('node_'+script)))
def dump(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def stage(name,base,n,slow):
 clock(name+'_start');start=time.monotonic();p=G/name;p.mkdir(exist_ok=False);ids=balanced(base,n);jobs=[{'id':a,'trial':t,'stage':name} for t in ids for a in ARMS];dump(p/'jobs.json',jobs)
 node('produce651.cjs',p/'jobs.json',p/'packets.jsonl',START.timestamp()+CAP-RESERVE)
 packets=[json.loads(x) for x in (p/'packets.jsonl').read_text().splitlines()];rows=[dict(measure(q), support=supports(q)) for q in packets];assert len(rows)==7*n
 with (p/'rows.jsonl').open('w') as f:
  for r in rows:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
 node('source_audit651.cjs',p/'packets.jsonl',p/'source_audit.json')
 slow_ids=ids[:slow] if name in ('pilot','control') else json.loads((D/'MAIN_AUDIT_FREEZE.json').read_text())['slow_trials'];audit=inspect(packets,rows,slow_ids);z=report(rows,n);dump(D/(name.upper()+'_SUMMARY.json'),z);(D/(name.upper()+'_TABLE.md')).write_text(markdown(z));dump(D/(name.upper()+'_CHECKPOINT.json'),{'status':'PASS','seconds':time.monotonic()-start,'audit':audit,'source_audit':json.loads((p/'source_audit.json').read_text())});clock(name+'_complete');return time.monotonic()-start
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='freeze':
  ids=balanced(651100000,64);by=collections.defaultdict(list)
  for t in ids:by[('en' if t%9<3 else 'fi',t%9)].append(t)
  # Cover all nine fixed-book residues, then round-robin fill 8/language.
  chosen=[]
  for lang in ('en','fi'):
   groups=[list(v) for (l,b),v in sorted(by.items()) if l==lang];chosen += [groups[i%len(groups)].pop(0) for i in range(8)]
  dump(D/'MAIN_AUDIT_FREEZE.json',{'slow_trials':chosen,'replay_trials':chosen[:4]+chosen[8:12],'rationale':'16 distinct balanced trials, round robin by fixed book; eight balanced regenerated blocks'});clock('freeze')
 elif cmd=='control':stage('control',651900000,2,2)
 elif cmd=='pilot':stage('pilot',651000000,16,2)
 elif cmd=='main':stage('main',651100000,64,0)
