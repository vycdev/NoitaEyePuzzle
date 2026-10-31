from source750 import *
from analysis750 import score,coherent,write_tables,seal_state
from physical747 import verify,null_verify

def specs(stage,n,machines,w='R0',placement='SITES',base=750100000,null_n=0,prefix=''):
 return [dict(trial=t,stage=stage,w=w,placement=placement,machines=machines,null=i<null_n,cell_prefix=prefix) for i,t in enumerate(balanced(base,n))]
def run(stage,jobs,cap):
 clock(stage+'_before');t0=time.monotonic();dest=G/stage;dest.mkdir(exist_ok=False);save('jobs.json',jobs,dest);expected=[]
 with (dest/'sources.jsonl').open('w') as f:
  for q in jobs:
   b=generate(q['trial'],q['w'],q['placement']);f.write(json.dumps(dict(**q,source=b),separators=(',',':'))+'\n')
   for m in q['machines']:
    expected.append((q['trial'],q['cell_prefix']+m))
    if q['null']:expected.append((q['trial'],q['cell_prefix']+m+'_NULL'))
 source_seconds=time.monotonic()-t0;assert source_seconds<cap
 with (dest/'worker.log').open('w') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker750.cjs'),str(dest/'sources.jsonl'),str(dest/'packets.jsonl'),str(min(time.time()+cap-source_seconds,START.timestamp()+12900))],env=env(),check=True,stdout=log,stderr=log,timeout=min(clock(stage+'_cipher_before'),cap-source_seconds))
 worker_seconds=time.monotonic()-t0-source_seconds;rows=[];parents={};last=None;chars=nullchars=0
 with (dest/'rows.jsonl').open('w') as f:
  for p in stream(dest/'packets.jsonl'):
   if last!=p['trial']:parents={};last=p['trial']
   if not p['control']:chars+=verify(p);parents[p['id']]=p
   else:nullchars+=null_verify(p,parents[p['parent_id']])
   r=score(p);rows.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 coherent(rows,expected);save('expected.json',expected,dest)
 meta=dict(status='PASS',jobs=len(jobs),rows=len(rows),seconds=time.monotonic()-t0,source_seconds=source_seconds,worker_seconds=worker_seconds,independent_physical_characters=chars,null_channel_roundtrip_characters=nullchars,packets=pin(dest/'packets.jsonl'),rows_pin=pin(dest/'rows.jsonl'))
 save(stage.upper()+'_CHECKPOINT.json',meta);clock(stage+'_checkpoint');assert meta['seconds']<cap
 return rows,meta
