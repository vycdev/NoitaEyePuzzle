import anatomy672 as a, json, pathlib,time,os,subprocess,sys,collections,datetime
sys.path.insert(0,str(a.G/'reused611'));from second599 import verify

def rows(path):
 with path.open() as f:
  for line in f:yield json.loads(line)
def null_check(p,parent):
 perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
 for i,(x,y) in enumerate(zip(p['S'],parent['S'])):
  assert collections.Counter(x)==collections.Counter(y)
  end=max(next((t for t,(v,w) in enumerate(zip(y,b)) if v!=w),min(len(y),len(b))) for j,b in enumerate(parent['S']) if i!=j)
  assert x[:end+1]==y[:end+1] and all(x[t]!=x[t-1] for t in range(1,len(x)))
 for h in parent['H']:
  for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   for t in range(start,start+h['length']):assert p['S'][body][t]==perm[parent['S'][body][t]]
def run():
 a.stamp('pilot_start');start=time.monotonic();freeze=json.loads((a.D/'PILOT_FREEZE.json').read_text());selected=set(freeze['trials']);orig=[p for p in rows(a.SRC/'packets.jsonl') if p['trial'] in selected];assert len(orig)==56
 env=os.environ.copy();env.update(EDIT_NAMESPACE='644000000',NOITA_DATA_ROOT=str(a.G/'public'),TMPDIR=str(a.G/'tmp'),XDG_CACHE_HOME=str(a.G/'cache'),UV_THREADPOOL_SIZE='1')
 dst=a.G/'pilot_regenerated.jsonl';assert not dst.exists();t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(a.G/'worker621.cjs'),str(a.G/'pilot_jobs.json'),str(dst),str(time.time()+3600)],check=True,env=env);regen=time.monotonic()-t;assert list(rows(dst))==orig
 t=time.monotonic();allint=[];parent={};physical=0;nulls=0
 for p in orig:
  if p['control']:null_check(p,parent[p['trial']]);nulls+=1
  else:
   if p['id']=='R_6_3':parent[p['trial']]=p
   verify(p);physical+=1
  x=a.intervals(p,a.scan_loop);y=a.intervals(p,a.scan_boolean);assert x==y;allint.extend(x)
 scanphys=time.monotonic()-t;assert physical==48 and nulls==8
 # Full-sized consumer was measured on 16,384 carriers in the pre-pilot control.
 ctl=json.loads((a.D/'EXTENDED_CONTROLS.json').read_text());forecast=2*(scanphys*16384/56 + regen*5 + ctl['full_consumer_seconds'])+1200
 remaining=7200-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T11:01:23+00:00')).total_seconds();result={'status':'PASS' if forecast<=5400 and forecast<=remaining else 'UNPOWERED_RUNTIME','blocks':8,'packets':len(orig),'physical_full_roundtrip':physical,'null_constraints':nulls,'all_scanner_intervals':len(allint),'true_seed_regeneration_seconds':regen,'scanning_physical_null_seconds':scanphys,'serialized_full_consumer_seconds':ctl['full_consumer_seconds'],'forecast_seconds':forecast,'remaining_cap_seconds':remaining,'formula':'2*(pilot scan plus full physical/null path scaled to all carriers + five times 8-block regeneration + full consumer) + 1200s reserve','seconds':time.monotonic()-start};a.save(a.D/'PILOT.json',result);a.stamp('pilot_end',**result);print(json.dumps(result))
if __name__=='__main__':run()
