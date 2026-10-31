"""Unedited pinned science with task-local adapters only."""
import sys,pathlib
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; P766=ROOT/'results/clean_class_corner_20261031'
sys.path.insert(0,str(P766))
import base766 as B
from base766 import *
D=ROOT/'results/marathon40_20261031';G=D/'generated'; START=datetime.datetime(2026,10,31,9,41,56,tzinfo=datetime.timezone.utc)
for module in [B,R,S,W]:module.G=G
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='769000000')
for name in ['core751.dylib','core759.dylib','odd764.dylib']:
 p=G/name
 if not p.exists():p.symlink_to(P766/'generated'/name)
def save(n,x,base=D):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['awake_seconds']<14400-(0 if delivery else 1500);return v

def seal(s):save('CONTROL_LEDGER.json',s);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
def state():assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip();return read(D/'CONTROL_LEDGER.json')
def augment(r):
 z=dict(r);ss=z.get('component_sizes',z.get('sizes'))
 if ss is None:ss=sorted(int(k)for k,v in z.get('class_histogram',z.get('component_histogram',{})).items()for _ in range(v)if int(k)>1)
 z['component_sizes']=ss;z['largest']=max(ss,default=0);z['n5']=ss.count(5)
 if 'lag'not in z:z['lag']=z.get('lag_counts',[0]*64)
 z['bins']=[sum(z['lag'][a:b])for a,b in[(0,4),(4,8),(8,16),(16,32),(32,64)]]
 # Historical schema adapter has no new counter or detector.
 if 'event_bins'not in z:z['event_bins']=[0]*5
 z.update(R.gates(z));z['CM5']=z['CM']and z['largest']<=5;z['RUN5']=z['largest']<=5 and z['n5']>=12
 z['FS5']=z['RUN5']and z['joint']and z['gates']['S2_band'];z['CM5F']=z['CM5']and z['RUN5'];z['NOBIN5']=z['NOBIN']and z['largest']<=5;z['NOBIN5F']=z['NOBIN']and z['RUN5']
 return z
EVENTS=['CM','CM5','CM5F','NOBIN','NOBIN5','NOBIN5F','RUN5','FS5','joint']
def summary(rs):
 rs=[augment(r)for r in rs];return dict(n=len(rs),scalar={f:describe([r[f]for r in rs])for f in['S2','E8','R','J','M','largest','n5',*FLOORS]},raw_bins=[describe([r['bins'][j]for r in rs])for j in range(5)],events={f:event([r[f]for r in rs])for f in EVENTS},gates={f:event([r['gates'][f]for r in rs])for f in rs[0]['gates']},run_cuts={str(k):event([r['largest']<=5 and r['n5']>=k for r in rs])for k in[8,12,16]},first_failure=dict(collections.Counter(r['first_failed']for r in rs)))
def keys(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);out=folder/'keys.jsonl';job=folder/'jobs.json';job.write_text(canon(jobs))
 if not out.exists():
  p=subprocess.Popen(['node',str(D/'keys769.cjs'),str(job),str(out),str(folder/'pins.json')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();start=time.monotonic()
  while p.poll()is None:
   time.sleep(.2)
   if time.monotonic()-start>90:raise RuntimeError('key child exceeded90 seconds; own-clock audit required')
  log=p.stdout.read().decode();(folder/'launch.log').write_text(log);assert p.returncode==0,log
 return {r['trial']:r for r in rows(out)}
