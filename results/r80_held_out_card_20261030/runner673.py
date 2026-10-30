"""Prerequisite-gated generation. Never creates stage storage on failed checks."""
import collections,datetime,json,os,pathlib,subprocess,time
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';START=datetime.datetime.fromisoformat('2026-10-30T11:07:33+00:00');DEADLINE=START.timestamp()+10800;RESERVE=1200
ARMS=('R_8_0','K0')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);obj={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':now.timestamp()-START.timestamp(),'remaining_seconds':DEADLINE-now.timestamp()}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(obj)+'\n')
 return obj
def gate(jobs,control,now=None):
 if not control:return 'FAILED_CONTROL'
 if (now if now is not None else time.time())>=DEADLINE-RESERVE:return 'EXHAUSTED_BUDGET'
 if not jobs:return 'EMPTY'
 grouped=collections.defaultdict(list)
 for q in jobs:grouped[q['trial']].append(q)
 if any(sorted(q['id'] for q in v)!=sorted(ARMS) or len({(q['stage'],q['book'],q['language']) for q in v})!=1 for v in grouped.values()):return 'INVALID_ROLES'
 return 'PASS'
def run(stage,jobs,control,now=None):
 state=gate(jobs,control,now)
 if state!='PASS':return {'status':state,'generated':False}
 g=G/stage;g.mkdir(exist_ok=False);(g/'jobs.json').write_text(json.dumps(jobs,sort_keys=True)+'\n');e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='673000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1',UV_THREADPOOL_SIZE='1')
 clock(stage+'_before_generation');t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker673.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(DEADLINE-RESERVE)],cwd=D.parents[1],env=e,check=True,timeout=max(1,DEADLINE-RESERVE-time.time()));clock(stage+'_generated');return {'status':'PASS','generated':True,'seconds':time.monotonic()-t}
