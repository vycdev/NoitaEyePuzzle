"""Serial synthetic source/dose study, 32-block excluded pilot and frozen main."""
from common701 import *
from analysis701 import score,verify,T
from consumer731 import summarize,render,dump,derive
from independent731 import rebuild
from bootstrap731 import bootstrap
import itertools
ARMS=['K0']+[f'{d}_SUM{m}' for d in ('UP','DOWN') for m in (3,4,6,8,12)]

def fullrun(S):
 for a,b in itertools.combinations(S,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  run=0
  for i in range(d+1,min(len(a),len(b))):
   run=run+1 if a[i]==b[i] else 0
   if run>=13:return True
 return False

def run(stage,base,n,null_n):
 clock(stage+'_before');start=time.monotonic();g=G/stage;g.mkdir(exist_ok=False)
 ts=balanced(base,n);allocated={t:dict(language='en' if t%9<3 else 'fi',book=t%9,null=i<null_n) for i,t in enumerate(ts)}
 jobs=[dict(id=a,trial=t,stage=stage,null=allocated[t]['null']) for t in ts for a in ARMS]
 save('allocation.json',allocated,g);save('jobs.json',jobs,g)
 # all IDs and null roles are assigned before any packet is generated.
 save(stage.upper()+'_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),n=n,null_n=null_n,arms=ARMS,allocation_pin=pin(g/'allocation.json'),jobs_pin=pin(g/'jobs.json')))
 node('worker701.cjs',g/'jobs.json',g/'packets.jsonl',int(START.timestamp()+CAP-RESERVE),timeout=clock(stage+'_encode_before'));encoded=time.monotonic()-start;clock(stage+'_encode_checkpoint')
 t0=time.monotonic();rs=[];parents={};sourcehash={};counts=collections.Counter();chars=0;nulls=0
 with (g/'rows.jsonl').open('w') as out:
  for p in rows(g/'packets.jsonl'):
   t=p['trial'];a=p['id'];
   if parents and next(iter(parents))[0]!=t:parents.clear()
   assert t in allocated and p['language']==allocated[t]['language'];assert p['book']['id'] is not None
   sourcehash.setdefault(t,p['source_hash']);assert sourcehash[t]==p['source_hash']
   if p['control']:
    assert allocated[t]['null'];A=T.S.null_verify(p,parents[t,p['parent_id']]);nulls+=1
   else:
    parents[t,a]=p;chars+=verify(p);counts[a]+=1
   r=score(p);r.update(book_id=t%9,source_hash=p['source_hash'],corner=r['group_corner'],Q=r['point'],full_run13=fullrun(p['S']),cap=r['closure_status']=='UNKNOWN');r['occupancy']=derive(r)['occupancy'];assert all(r[k]==v for k,v in derive(r).items());rs.append(r);out.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
   if len(rs)%256==0:print(stage,'measured',len(rs),flush=True)
 scoretime=time.monotonic()-t0;clock(stage+'_measurement_checkpoint');t0=time.monotonic()
 z=summarize(rs,allocated,ARMS);assert z==rebuild(rs,allocated,ARMS)
 (D/(stage.upper()+'_SUMMARY.json')).write_text(dump(z));(D/(stage.upper()+'_TABLE.md')).write_text(render(z))
 b=bootstrap(rs,allocated,ARMS);(D/(stage.upper()+'_BOOTSTRAP.json')).write_text(dump(b));reporttime=time.monotonic()-t0
 assert counts=={a:n for a in ARMS} and nulls==null_n*len(ARMS)
 save(stage.upper()+'_CHECKPOINT.json',dict(status='COMPLETE',n=n,null_n=null_n,originals=sum(counts.values()),nulls=nulls,physical_characters=chars,seconds={'encode_and_null':encoded,'measure_and_replay':scoretime,'report':reporttime,'total':time.monotonic()-start},packets=pin(g/'packets.jsonl'),rows=pin(g/'rows.jsonl')));clock(stage+'_checkpoint')
 return rs
if __name__=='__main__':
 if sys.argv[1]=='pilot':run('pilot',731100000,32,32)
 elif sys.argv[1]=='main':run('main',731200000,512,128)
