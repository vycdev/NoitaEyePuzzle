#!/Users/vycdev/eyeloop/venv/bin/python
import os,sys,pathlib,json,time,subprocess,shutil,collections
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030');sys.path.insert(0,str(SRC));sys.path.insert(0,str(SRC/'reused611'))
from shape684 import route_a,route_b,save,ARMS
import audit611 as A
from second599 import verify

def run(n):
 start=time.monotonic();jobs=json.loads((SRC/'generated/main/jobs.json').read_text());ids=list(dict.fromkeys(j['trial'] for j in jobs))[:n];selected=set(ids);pk=[];rs={}
 with (SRC/'generated/main/packets.jsonl').open() as fp,(SRC/'generated/main/rows.jsonl').open() as fr:
  for pl,rl in zip(fp,fr):
   p=json.loads(pl);r=json.loads(rl)
   if p['trial'] in selected:pk.append(p);rs[p['id'],p['trial']]=r
   if len(pk)==n*5:break
 assert len(pk)==n*5 and all({p['id'] for p in pk if p['trial']==t}==set(ARMS) for t in ids)
 phys=time.monotonic()
 chars=sum(verify(p) for p in pk);physical=time.monotonic()-phys
 tick=time.monotonic();aud=[]
 for p in pk:
  H=A.slow_detect(p['S']);assert H==p['H'] and route_a(H)==route_b(H)
  f=A.slow_floors(p['S'],H);hit,opp=A.slow_lags(p['S']);corner=f['joint'] and 45<=sum(hit[:32])<=95 and sum(hit[:4])/sum(opp[:4])<=6/144 and sum(hit[4:8])/sum(opp[4:8])>=8/144
  assert corner==rs[p['id'],p['trial']]['group_corner'];aud.append({'trial':p['trial'],'id':p['id'],'language':p['language'],'book':p['book']['id'],'corner':corner})
 discovery=time.monotonic()-tick
 count=1 if n==1 else 8;rid=ids[:count];base=G/('regen_pilot' if n==1 else 'regen_final');base.mkdir(exist_ok=False);closure=base/'factory';closure.mkdir();shutil.copy(SRC/'worker661.cjs',closure);shutil.copytree(SRC/'reused611',closure/'reused611');shutil.copytree(SRC/'generated/public',closure/'public')
 js=[j for j in jobs if j['trial'] in rid];(closure/'jobs.json').write_text(json.dumps(js));env=os.environ.copy();env.update(EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(closure/'public'),TMPDIR=str(base),XDG_CACHE_HOME=str(base),PYTHONDONTWRITEBYTECODE='1')
 tick=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(closure/'worker661.cjs'),str(closure/'jobs.json'),str(closure/'packets.jsonl'),str(time.time()+1800)],check=True,env=env);regentime=time.monotonic()-tick
 regen=[json.loads(x) for x in (closure/'packets.jsonl').open()];original=[p for p in pk if p['trial'] in rid];assert regen==original and all(route_a(p['H'])==route_b(p['H']) for p in regen)
 save('VALIDATION_PILOT.json' if n==1 else 'VALIDATION.json',{'status':'PASS','selected':aud,'distinct_blocks':ids,'physical_packets':len(pk),'physical_characters':chars,'physical_seconds':physical,'independent_discovery_corner_seconds':discovery,'regenerated_blocks':rid,'regenerated_packets':len(regen),'regeneration_seconds':regentime,'full_object_equality':True,'elapsed':time.monotonic()-start})
if __name__=='__main__':run(int(sys.argv[1]))
