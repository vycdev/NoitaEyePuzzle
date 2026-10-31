print('777_COMMON_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib,json,hashlib,time,datetime,collections,itertools,statistics,math,ctypes as C,types,importlib.util,subprocess,contextlib
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
START=datetime.datetime(2026,10,31,14,41,10,tzinfo=datetime.timezone.utc)
def relocated(name,path):
 m=types.ModuleType(name);m.__file__=str(D/path.name);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),'exec'),m.__dict__);return m
sys.path[:0]=[str(D),str(ROOT/'results/clean_class_corner_20261031'),str(ROOT/'results/delay_window_text_20261031'),str(ROOT/'results/restart_anatomy_20261031'),str(ROOT/'results/floor_multiplicity_20261031')]
B772=relocated('base772',ROOT/'results/delay_window_text_20261031/base772.py')
from base772 import B,R,S,W,F,ODD,np,canon,digest,rows,read,sha,L,OFF,FLOORS,interval,tail,event,describe,paired,paired_counts
import reduce772 as V772
import source772 as S772
import io768 as IO
import kernel768 as K768
# common770 imports cohort768, whose definitions have no top-level draws.
import common770 as V770
import reduce770 as RED770
from scipy.stats import beta,binom
from functools import lru_cache
for m in [B772,B,R,S,W,F,ODD,IO,K768,V770,RED770,S772,V772]:
 if hasattr(m,'G'):m.G=G
 if hasattr(m,'D'):m.D=D
 if hasattr(m,'START'):m.START=START
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='777000000')
SAVED=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main')
_plain_read=read
def read(p):
 q=_plain_read(p)
 if isinstance(q,dict)and q.get('task777_bulk_json'):
  target=ROOT/q['path'];assert str(target.resolve()).startswith(str(G.resolve())+'/');assert sha(target)==q['sha256'];return json.loads(target.read_text())
 return q
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(exist_ok=True,parents=True);data=json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n'
 if base==D and len(data.encode())>850000:
  target=G/'tables'/n;target.parent.mkdir(exist_ok=True,parents=True);target.write_text(data);p.write_text(json.dumps(dict(task777_bulk_json=True,path=str(target.relative_to(ROOT)),sha256=sha(target),bytes=target.stat().st_size,reason='Full descriptive table in ignored generated storage; exact reconstruction from pinned scripts/seeds and manifest.'),sort_keys=True,indent=2)+'\n')
 else:p.write_text(data)
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<14400-(0 if delivery else 1500);return v
def checkpoint(stage,**kw):save(stage.upper()+'_CHECKPOINT.json',dict(clock=clock(stage+'_checkpoint'),**kw))
def native():R.native();S.native_source()
def seal(st):save('CONTROL_LEDGER.json',st);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
def state():
 assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
def hits(ct):
 _,hs,n=R.detect(ct)
 return [dict(i=h.i,j=h.j,offset=h.d,start=h.s,end=h.t)for h in hs[:n]]
def augment(r,ct=None):
 z=V772.augment(r)
 if ct is not None:
  hs=hits(ct);mm=V770.metrics(hs);z.update(merged_windows=mm['M'],X=mm['X'],closures_m=mm['closures_m'],rank_bins=V772.rank_bins(ct));z=V772.augment(z)
 z['M_graph']=z['M'];z['M']=z.get('merged_windows',None)
 nf=all(z['gates'][k]for k in ['no_doubles','S2_band','bin1','bin2','R_band','J_band'])
 z.update(CMm=z['MF']and nf,CMm5=z['MF']and nf and z['largest']<=5,LATE4=z['bins'][3]>=28 and z['bins'][2]<=24)
 z['LCM']=z['CMm']and z['LATE4'];return z
def measure(q):
 z=augment(W.measured(q),q['S']);z.update({k:q[k]for k in ['mode','plan_hash']if k in q});gap=[sum(body[t]==body[t+g]for body in q['S']for t in range(len(body)-g))for g in range(2,13)];z['gap_counts']=gap;z['Omega']=sum(gap[1::2])/sum(gap)if sum(gap)else None;return z
def keys(jobs,folder):
 folder.mkdir(exist_ok=True,parents=True);job=folder/'jobs.json';out=folder/'keys.jsonl';job.write_text(canon(jobs))
 if not out.exists():
  cmd=[str(G/'watch777'),'keys_'+folder.name,'240',str(D/'keyexec777.py'),str(job),str(out),str(folder/'pins.json')]
  p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();log=p.stdout.read();rc=p.wait();(folder/'launch.log').write_bytes(log);assert rc==0,log[-2000:]
 return {q['trial']:q for q in rows(out)}
def desc(v):return V770.desc(v)
def ev(v):return V770.event(list(v))
def ptest(a,b):return paired(list(a),list(b))
