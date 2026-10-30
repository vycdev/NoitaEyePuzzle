from source747 import *
from analysis747 import score,coherent,summary,markdown,report,seal_state
from physical747 import verify,null_verify
import subprocess
def specs(stage,n,machines,s=0,placement='PROPORTIONAL',base=747100000,null_n=0,variant='FULL',prefix='',kind='GIBBS'):
 return [dict(trial=t,stage=stage,s=s,placement=placement,variant=variant,kind=kind,machines=machines,null=i<null_n,cell_prefix=prefix) for i,t in enumerate(balanced(base,n))]
def run(stage,jobs,cap):
 clock(stage+'_before');t0=time.monotonic();dest=G/stage;dest.mkdir(exist_ok=False);save('jobs.json',jobs,dest);expected=[];source_records=[]
 with (dest/'sources.jsonl').open('w') as f:
  for q in jobs:
   b=public_windows(q['trial']) if q.get('kind')=='PUBLIC' else generate(q['trial'],q.get('s',0),q.get('placement','PROPORTIONAL'),q.get('variant','FULL'),q.get('kind','GIBBS'),q.get('sweeps',32))
   if b['status']!='PASS':raise RuntimeError(dict(stage=stage,source=b,reason='bounded placement failed; not a proof of infeasibility'))
   source_records.append({k:b[k] for k in ('trial','s','realized_s','placement','variant','kind','source_hash','diagnostics','redraws','runs','book')})
   f.write(json.dumps(dict(**q,source=b),separators=(',',':'))+'\n')
   for m in q['machines']:
    expected.append((q['trial'],q['cell_prefix']+m))
    if q['null']:expected.append((q['trial'],q['cell_prefix']+m+'_NULL'))
 source_seconds=time.monotonic()-t0
 assert source_seconds<cap
 with (dest/'worker.log').open('w') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker747.cjs'),str(dest/'sources.jsonl'),str(dest/'packets.jsonl'),str(min(time.time()+cap-source_seconds,START.timestamp()+12900))],env=env(),check=True,stdout=log,stderr=log,timeout=min(clock(stage+'_cipher_before'),cap-source_seconds))
 worker_seconds=time.monotonic()-t0-source_seconds;rows=[];parents={};last=None;chars=nullchars=0
 with (dest/'rows.jsonl').open('w') as f:
  for p in stream(dest/'packets.jsonl'):
   if last!=p['trial']:parents={};last=p['trial']
   if not p['control']:chars+=verify(p);parents[p['id']]=p
   else:nullchars+=null_verify(p,parents[p['parent_id']])
   r=score(p);rows.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 coherent(rows,expected);save('expected.json',expected,dest);save('source_records.json',source_records,dest)
 meta=dict(status='PASS',jobs=len(jobs),rows=len(rows),seconds=time.monotonic()-t0,source_seconds=source_seconds,worker_seconds=worker_seconds,independent_physical_characters=chars,null_composite_roundtrip_characters=nullchars,packets=pin(dest/'packets.jsonl'),rows_pin=pin(dest/'rows.jsonl'))
 save(stage.upper()+'_CHECKPOINT.json',meta);clock(stage+'_checkpoint');assert meta['seconds']<cap
 return rows,meta
def descriptive(rows,name,base=P):
 z=dict(label='DESCRIPTIVE',groups=summary(rows),row_order=list(dict.fromkeys(r['id'] for r in rows)));save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z
