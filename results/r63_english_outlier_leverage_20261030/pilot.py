import os,time,json,pathlib,datetime,subprocess,math
import counters,corner,audits,consumer,rebuild
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main');pre=json.loads((D/'PRESELECTION.json').read_text());trials=set(pre['pilot_18_blocks']);seed=set(pre['seed_8_blocks']);assert seed<=trials
clock=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
t0=time.monotonic();original={};saved={}
for line in open(P/'rows.jsonl'):
 r=json.loads(line)
 if r['trial'] in trials and r['id'] in consumer.ARMS:saved[r['trial'],r['id']]=r
for line in open(P/'packets.jsonl'):
 p=json.loads(line)
 if p['trial'] in trials and (p['id'] in consumer.ARMS or (p['trial'] in seed and p['id']=='R_6_3_NULL')):original[p['trial'],p['id']]=p
assert len(saved)==36 and len(original)==44
io=time.monotonic()-t0;t=time.monotonic();rows=[];counter_seconds=0;graph_seconds=0;physical_seconds=0
for key,r in saved.items():
 p=original[key];tt=time.monotonic();a=counters.sparse(p['S'],p['H']);b=counters.dense(p['S'],p['H']);counter_seconds+=time.monotonic()-tt
 for x,y in zip(a,b):assert x is None and y is None or abs(x-y)<1e-12,(key,a,b)
 tt=time.monotonic();g=corner.evaluate(p['S'],p['H']);graph_seconds+=time.monotonic()-tt
 for x,y in [('corner','group_corner'),('joint','joint'),('passages','passages'),('extras','extras'),('closures','closures'),('noncommuting','noncommuting'),('triangle_agreements','triangle_agreements'),('triangle_failures','triangle_failures'),('S2','S2'),('doubles','doubles')]:assert g[x]==r[y],(key,x,g[x],r[y])
 name='C6' if p['id']=='R_6_3' else 'EW_bc';v=a[0 if name=='C6' else 1];assert abs(v-r[name])<1e-10,(key,name,v,r[name])
 tt=time.monotonic();audits.physical(p);physical_seconds+=time.monotonic()-tt
 rows.append(dict(trial=p['trial'],arm=p['id'],language=p['language'],book=p['book']['id'],corner=g['corner'],value=v))
(G/'pilot_rows.json').write_text(json.dumps(rows,sort_keys=True)+'\n')
# Two complete source blocks, both arms, one per language.
selected=[next(x for x in pre['pilot_18_blocks'] if x%9<3),next(x for x in pre['pilot_18_blocks'] if x%9>=3)]
t=time.monotonic()
for trial in selected:
 for arm in consumer.ARMS:
  p=original[trial,arm];h=audits.discover(p['S']);assert h==p['H'];g=corner.evaluate(p['S'],h);assert g['corner']==saved[trial,arm]['group_corner'];assert counters.sparse(p['S'],h)==counters.sparse(p['S'],p['H'])
discovery_seconds=time.monotonic()-t
# Recreate original jobs including the parent null draw and compare complete packets.
mirror=G/'mirror';jobs=[q for q in json.loads((P/'jobs.json').read_text()) if q['trial'] in seed and q['id'] in consumer.ARMS];(mirror/'seed_jobs.json').write_text(json.dumps(jobs)+'\n');env=os.environ.copy();env.update(EDIT_NAMESPACE='644000000',NOITA_DATA_ROOT=str(mirror/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1');t=time.monotonic()
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(mirror/'worker621.cjs'),str(mirror/'seed_jobs.json'),str(mirror/'seed_packets.jsonl'),str(datetime.datetime(2026,10,30,12,40,tzinfo=datetime.timezone.utc).timestamp())],env=env,check=True,cwd=D)
replay_seconds=time.monotonic()-t; regenerated=[json.loads(s) for s in open(mirror/'seed_packets.jsonl')];assert len(regenerated)==24
for p in regenerated:assert p==original[p['trial'],p['id']],(p['trial'],p['id'])
# Actual consumers at full size on coherent test arrays; no census data expanded.
mock=[]
for trial in range(4096):
 book=consumer.BOOKS[trial%9];lang='en' if trial%9<3 else 'fi'
 for arm in consumer.ARMS:mock.append(dict(trial=trial,arm=arm,book=book,language=lang,corner=trial%5!=0,value=100 if book==1400 else 0))
t=time.monotonic();table=consumer.full(mock);boots=consumer.bootstrap(mock,2000);render=consumer.render(table['tables']);rebuild.compare(mock);json.dumps([table,boots,render],allow_nan=False);aggregate_seconds=time.monotonic()-t
# Conservative forecast for remaining read/recount + 32 physical + 32 rediscover + seed/rebuild/bootstrap replay + delivery.
project=io+counter_seconds/36*8192+graph_seconds/36*8192+physical_seconds/36*32+discovery_seconds/4*32+replay_seconds+2*aggregate_seconds
elapsed=time.monotonic()-t0;utc_elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime(2026,10,30,11,1,7,tzinfo=datetime.timezone.utc)).total_seconds();bound=2*project+1200;released=bound<=5400 and bound<=7200-utc_elapsed
out={'start_reference_utc':'2026-10-30T11:01:07Z','end_utc':clock(),'pilot_blocks':pre['pilot_18_blocks'],'pilot_packets':36,'true_regenerated_blocks':sorted(seed),'seed_packets_compared':24,'slow_discovery_packets':4,'counter_seconds':counter_seconds,'corner_seconds':graph_seconds,'physical_seconds':physical_seconds,'slow_discovery_seconds':discovery_seconds,'seed_seconds':replay_seconds,'full_size_aggregation_bootstrap_render_rebuild_seconds':aggregate_seconds,'input_scan_seconds':io,'remaining_projection_seconds':project,'twice_projection_plus_delivery_seconds':bound,'awake_elapsed_seconds':utc_elapsed,'status':'RELEASED' if released else 'UNPOWERED_RUNTIME'}
(D/'PILOT.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out),flush=True)
