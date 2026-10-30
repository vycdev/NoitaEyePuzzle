import collections,json,os,pathlib,shutil,subprocess,sys,time
import consumer720 as c
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';S=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030');sys.path[:0]=[str(S),str(S/'reused611')]
import audit720 as audit
from second599 import verify as old_verify
from physical720 import verify
start=time.monotonic();ids=[];packets=[];rows=[]
with (S/'generated/main/packets.jsonl').open() as pf,(S/'generated/main/rows.jsonl').open() as rf:
 for pl,rl in zip(pf,rf,strict=True):
  p=json.loads(pl);r=json.loads(rl)
  if p['trial'] not in ids:
   if len(ids)==18:break
   ids.append(p['trial'])
  packets.append(p);rows.append(r)
stream=time.monotonic();assert len(packets)==90 and len(ids)==18
assert len({(p['language'],p['book']['id']) for p in packets})==9
small=[]
for p,r in zip(packets,rows):
 a=collections.Counter(w['length'] for w in p['H']);b=c.histogram(p['H']);assert a==b and {str(k):v for k,v in a.items()}==r['passage_histogram']
 small.append(dict(trial=p['trial'],arm=p['id'],language=p['language'],book=p['book']['id'],corner=r['group_corner'],hist=dict(a)))
hist=time.monotonic(); tab=c.summary(small);boot=c.bootstrap(small);markdown=c.markdown(tab,boot)
import reference720 as ref
assert tab==ref.reference(small) and boot==ref.reference_boot(small) and markdown==ref.reference_markdown(tab)
consume=time.monotonic()
for p,r in zip(packets[:5],rows[:5]):
 h=audit.slow_detect(p['S']);assert h==p['H'];f=audit.slow_floors(p['S'],h);hit,opp=audit.slow_lags(p['S']);assert all(r[k]==v for k,v in f.items()) and r['lag_counts']==hit and r['opportunities']==opp and r['S2']==sum(hit[:32]) and r['occupancy_1_4']==sum(hit[:4])/sum(opp[:4]) and r['occupancy_5_8']==sum(hit[4:8])/sum(opp[4:8]);corner=f['joint'] and 45<=sum(hit[:32])<=95 and sum(hit[:4])/sum(opp[:4])<=6/144 and sum(hit[4:8])/sum(opp[4:8])>=8/144;assert corner==r['group_corner']
discovery=time.monotonic();characters=sum(verify(p) for p in packets);physical=time.monotonic();assert characters==sum(old_verify(p) for p in packets);oldphysical=time.monotonic()
base=G/'pilot_factory';base.mkdir();shutil.copy(S/'worker661.cjs',base);shutil.copytree(S/'reused611',base/'reused611');shutil.copytree(S/'generated/public',base/'public')
jobs=json.loads((S/'generated/main/jobs.json').read_text());js=[j for j in jobs if j['trial']==ids[0]];(base/'jobs.json').write_text(json.dumps(js));env=os.environ.copy();env.update(EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(base/'public'),TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1');subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(base/'worker661.cjs'),str(base/'jobs.json'),str(base/'packets.jsonl'),str(time.time()+1800)],check=True,env=env)
assert [json.loads(x) for x in (base/'packets.jsonl').open()]==packets[:5];end=time.monotonic()
# Conservative doubled per-packet pilot estimates + independently measured full consumer/control timings + 20-minute reserve.
projected=(stream-start)*45056/90+(hist-stream)*45056/90+(discovery-consume)*80/5+(physical-discovery)*45056/90+(end-oldphysical)*40/5+110
elapsed=end-start;remaining=10800-(time.time()-1793366491) # overridden below by fixed UTC epoch
from datetime import datetime,timezone
remaining=(datetime(2026,10,30,16,21,31,tzinfo=timezone.utc)-datetime.now(timezone.utc)).total_seconds()
receipt={'status':'PASS' if 2*projected+1200<remaining else 'NO_RELEASE','blocks':ids,'books':sorted({str((p['language'],p['book']['id'])) for p in packets}),'packets':90,'seconds':{'stream':stream-start,'routes':hist-stream,'consumer_and_reference_small':consume-hist,'discovery_5':discovery-consume,'native_physical_90':physical-discovery,'reference_physical_90':oldphysical-physical,'regeneration_5':end-oldphysical},'characters':characters,'full_object_equality':True,'projected_remaining_seconds':projected,'twice_projection_plus_reserve':2*projected+1200,'remaining_seconds':remaining}
(D/'PILOT.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
