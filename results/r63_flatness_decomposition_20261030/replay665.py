import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,sys,subprocess,time,hashlib
from engine665 import D,G,MAIN,OPEN,clock,lines,dump,dense,sparse,decomp,getrows,readpackets,writer
import consumer665
sys.path.insert(0,str(D/'generated/replay/reused611'))
from second599 import verify

def replay(ids,expected,stage):
 jobs=[x for x in json.load(open(MAIN/'jobs.json')) if x['trial'] in ids and x['id'] in ('R_6_3','K0')]; g=G/'replay'/stage;g.mkdir(exist_ok=False);dump(g/'jobs.json',jobs)
 env=os.environ.copy();env.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='644000000',NOITA_DATA_ROOT=str(G/'replay/public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'replay/worker621.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(int(time.time()+min(clock(stage+'_node'),3600)-1200))],check=True,env=env)
 fresh=[p for p in lines(g/'packets.jsonl') if not p['control']]; old={(p['trial'],p['id']):p for p in expected};assert len(fresh)==2*len(ids)
 for p in fresh:
  assert p==old[p['trial'],p['id']]; assert abs(decomp(dense(p['S']))['b']-decomp(dense(old[p['trial'],p['id']]['S']))['b'])<1e-10
 return {'ids':sorted(ids),'packets':len(fresh),'complete_packet_equal':True}

def pilot():
 clock('pilot_before'); t=time.monotonic(); rs=getrows();ids=[644200000,644200001,644200002,644200003];ps=readpackets(set(ids)); raw=time.monotonic()-t
 assert len(ps)==8; assert sorted(p['language'] for p in ps)==['en']*4+['fi']*4
 t=time.monotonic();out=writer(ps,[rs[p['trial'],p['id']] for p in ps],ids,G/'pilot_rows.jsonl');count=time.monotonic()-t
 t=time.monotonic();chars=sum(verify(p) for p in ps); physical=time.monotonic()-t
 t=time.monotonic(); rr=replay(ids,ps,'pilot_regen');regen=time.monotonic()-t
 # Four source blocks repeated to full shape, resampled in real code; synthetic timings only.
 path=G/'pilot_expanded.jsonl'
 with path.open('x') as f:
  for i in range(4096):
   for r in out[(i%4)*2:(i%4)*2+2]:
    r=dict(r,trial=800000000+i);f.write(json.dumps(r,separators=(',',':'))+'\n')
 t=time.monotonic();consumer665.consume(path,G/'pilot_summary',2000);boot=time.monotonic()-t
 t=time.monotonic();consumer665.consume(path,G/'pilot_rebuild',2000);rebuild=time.monotonic()-t
 for name in ('SUMMARY.json','TABLES.md'):assert (G/'pilot_summary'/name).read_bytes()==(G/'pilot_rebuild'/name).read_bytes()
 forecast=raw+count*1024+physical*4+regen*2+boot+rebuild
 remaining=clock('pilot_measurement_checkpoint');gate=2*forecast+1200<=min(5400,remaining)
 receipt={'four_distinct_ids':ids,'raw_scan_seconds':raw,'four_block_count_seconds':count,'physical_replay_seconds':physical,'physical_packets':8,'physical_characters':chars,'seed_regeneration_seconds':regen,'regeneration':rr,'bootstrap_full_shape_seconds':boot,'empty_reconstruction_seconds':rebuild,'forecast_seconds':forecast,'twice_forecast_plus_reserve_seconds':2*forecast+1200,'remaining_seconds':remaining,'pass':gate,'formula':'full scan + 1024*4-block counting + 4*physical (32 packets) + 2*regeneration (16 packets) + bootstrap + empty rebuild; doubled plus 1200s reserve <= 5400 and remaining'}
 dump(D/'PILOT.json',receipt);clock('pilot_checkpoint');assert gate
if __name__=='__main__':pilot()
