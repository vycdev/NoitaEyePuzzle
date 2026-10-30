"""Serial frozen pilot, own physical and literal audits, seed replay and timing gate."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pathlib,json,time,datetime,subprocess,hashlib,sys
from physical703 import physical,null_verify
from report703 import score
from literal703 import discover
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';A=json.loads((D/'ALLOCATION.json').read_text());START=datetime.datetime.fromisoformat('2026-10-30T12:35:42+00:00');deadline=START.timestamp()+10800
os.environ.update(EDIT_NAMESPACE='703000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
for k in ('tmp','cache'):(G/k).mkdir(exist_ok=True)
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);z={'stage':stage,'utc':now.isoformat(),'elapsed':(now-START).total_seconds(),'remaining':deadline-now.timestamp()};print(json.dumps(z),flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 if z['remaining']<=1200:raise TimeoutError('delivery reserve')
 return z['remaining']
def run(jobs,p):
 inp=p.with_suffix('.jobs.json');inp.write_text(json.dumps(jobs)+'\n');t=time.monotonic()
 with (p.with_suffix('.log')).open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker703.cjs'),str(inp),str(p),str(deadline-1200)],env=os.environ,stdout=log,stderr=log,check=True,timeout=max(1,deadline-time.time()-1200))
 return time.monotonic()-t
def read(p):return [json.loads(x) for x in p.read_text().splitlines()]
clock('pilot_before');p=G/'pilot_packets.jsonl';jobs=[{'trial':t,'null':True} for t in A['pilot']];generate=run(jobs,p);packets=read(p);assert len(packets)==64
clock('pilot_generation_checkpoint');t=time.monotonic();originals={};chars=0;nulls=0
for q in packets:
 if q['status']=='CAP' if 'status' in q else False:continue
 if not q['id'].endswith('_NULL'):chars+=physical(q);originals[q['trial'],q['id']]=q
 else:null_verify(originals[q['trial'],q['id'][:-5]],q);nulls+=1
physical_s=time.monotonic()-t;clock('pilot_physical_checkpoint');t=time.monotonic();rows=[]
for q in packets:
 if q.get('status')=='CAP':rows.append({k:q[k] for k in ('trial','id','language','book','status')});continue
 rows.append(score(q))
score_s=time.monotonic()-t;clock('pilot_counter_checkpoint');t=time.monotonic()
for q in packets:
 if q.get('status')!='CAP':assert discover(q['S'])==q['H']
literal_s=time.monotonic()-t;clock('pilot_literal_checkpoint')
# Eight balanced, spanning books; serial true seed replay in new initially empty destination.
selection=[];counts={'en':0,'fi':0}
for q in jobs:
 lang='en' if q['trial']%9<3 else 'fi'
 if counts[lang]<4:selection.append(q);counts[lang]+=1
replay=G/'pilot_replay.jsonl';replay_s=run(selection,replay);again=read(replay);chosen={x['trial'] for x in selection};assert again==[x for x in packets if x['trial'] in chosen]
clock('pilot_replay_checkpoint');instrument=json.loads((D/'INSTRUMENTS.json').read_text());report_cost=instrument['seconds']/2
# Every main original physically replayed; all nulls validated; 64 literal main audits;
# score extrapolated per packet, plus replay and complete independent report/rebuild.
remaining=clock('runtime_decision_before');np=len(packets);gen_est=generate*(1024/16);physical_est=physical_s*(2048/32);score_est=score_s*(2560/np);literal_est=literal_s*(64/np);replay_est=replay_s;estimated=gen_est+physical_est+score_est+literal_est+replay_est+report_cost
result={'pilot_blocks':16,'packets':len(packets),'originals':len(originals),'null_success':nulls,'null_caps':32-nulls,'characters_checked':chars,'independent_literal_packets':sum(q.get('status')!='CAP' for q in packets),'replayed_blocks':len(selection),'replayed_packets':len(again),'seconds':{'generation':generate,'physical':physical_s,'score':score_s,'literal':literal_s,'replay':replay_s,'report_and_rebuild_estimate':report_cost},'projection':{'generation':gen_est,'physical':physical_est,'score':score_est,'literal':literal_est,'replay':replay_est,'report_and_rebuild':report_cost,'total':estimated,'twice_plus_reserve':2*estimated+1200,'remaining':remaining},'status':'PASS' if 2*estimated+1200<remaining else 'INCOMPLETE_RUNTIME'}
(D/'PILOT.json').write_text(json.dumps(result,indent=2)+'\n');(G/'pilot_rows.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows));clock('pilot_checkpoint');print(json.dumps(result),flush=True)
