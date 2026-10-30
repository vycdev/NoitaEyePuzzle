"""Single-worker fresh packet production and independent scoring."""
import datetime,json,os,pathlib,subprocess,sys,time
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
from scorer691 import score
from audit691 import physical,null
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';START=datetime.datetime.fromisoformat('2026-10-30T11:51:09+00:00');DEADLINE=START.timestamp()+10800

def clock(stage,reserve=1200):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();v={'stage':stage,'utc':now.isoformat(),'charged_awake_seconds':elapsed,'remaining_seconds':10800-elapsed}
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v,sort_keys=True)+'\n')
    if v['remaining_seconds']<=reserve:raise TimeoutError('delivery reserve')
    return v['remaining_seconds']

def generate(stage,mode='normal'):
    clock(stage+'_before');jobs=G/(stage+'_jobs.json');packets=G/(stage+'_packets.jsonl');rows=G/(stage+'_rows.jsonl');t=time.monotonic()
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'runner691.cjs'),str(jobs),str(packets),str(DEADLINE-1200),mode],check=True,env=os.environ.copy(),timeout=max(1,clock(stage+'_worker_before')))
    gen=time.monotonic()-t;t=time.monotonic();audit=score_seconds=0;parents={};counts={'OK':0,'NULL_CAP':0};characters=0
    with packets.open() as src,rows.open('x') as out:
        for line in src:
            p=json.loads(line)
            if p['status']=='NULL_CAP' if 'status' in p else False:
                r={k:p[k] for k in ('trial','id','parent_id','language','book','source_hash','status')}
            else:
                ta=time.monotonic()
                if p['id'].endswith('_NULL'):characters+=null(p,parents[p['parent_id']])
                else:parents[p['id']]=p;characters+=physical(p)
                audit+=time.monotonic()-ta;ts=time.monotonic();r=score(p);score_seconds+=time.monotonic()-ts
            counts[r['status']]+=1;out.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
    result={'stage':stage,'generation_seconds':gen,'score_seconds':score_seconds,'audit_seconds':audit,'row_processing_seconds':time.monotonic()-t,'counts':counts,'audited_characters':characters}
    (D/(stage.upper()+'_CHECKPOINT.json')).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');clock(stage+'_checkpoint');return result
if __name__=='__main__':generate(*sys.argv[1:])
