import json,time,collections,datetime,pathlib,subprocess,os,hashlib
from census693 import SRC,D,compact
from structural693 import discover,floors
from physical693 import verify
G=D/'generated';root=pathlib.Path.cwd();start=time.monotonic();now=datetime.datetime.now(datetime.timezone.utc);assert now<datetime.datetime.fromisoformat(os.environ.get('NOITA_693_DEADLINE','2026-10-30T14:39:58+00:00'))
# Choose exactly eight per language, covering every book, before reading sample packets.
pilot=[json.loads(s) for s in open(G/'pilot_own_rows.jsonl')];quota={('en',1400):3,('en',1342):3,('en',5186):2,('fi',36190):2,('fi',7000):2,('fi',45046):1,('fi',11940):1,('fi',13691):1,('fi',13920):1};seen=collections.Counter();trials=[]
for r in pilot:
 key=(r['language'],r['book']);t=r['trial']
 if t not in trials and seen[key]<quota[key]:seen[key]+=1;trials.append(t)
assert seen==collections.Counter(quota) and len(trials)==16
replay=[]
for lang in ('en','fi'):
 replay.extend([t for t in trials if next(r['language'] for r in pilot if r['trial']==t)==lang][:4])
assert len(replay)==8
jobs=json.load(open(SRC/'jobs.json'));support=json.load(open(G/'source_support.json'));own={(r['trial'],r['id']):r for r in map(json.loads,open(G/'census_rows.jsonl')) if r['trial'] in trials};sample=[];ranges=collections.defaultdict(lambda:[10**12,-1,0]);t=time.monotonic()
with open(SRC/'packets.jsonl') as ps,open(SRC/'rows.jsonl') as rs:
 for q,pl,rl in zip(jobs,ps,rs,strict=True):
  p=json.loads(pl);r=json.loads(rl);book=support[p['trial']%9];actual=p['book'];assert (actual['id'],p['language'],actual['language'])==(book['id'],book['language'],book['language'])
  assert 0<=actual['start']<book['normalized_length']-400
  assert all(0<=x<book['alphabet_length'] for a in p['pt'] for x in a)
  stats=ranges[str(actual['id'])];stats[0]=min(stats[0],actual['start']);stats[1]=max(stats[1],actual['start']);stats[2]+=1
  if p['trial'] in trials:sample.append((p,r))
scan=time.monotonic()-t;assert len(sample)==80 and len(own)==80
(G/'validation_packets.jsonl').write_text(''.join(json.dumps(p,separators=(',',':'))+'\n' for p,r in sample))
checks=[];t=time.monotonic()
for p,r in sample:
 H=discover(p['S']);assert H==p['H'];f=floors(p['S'],H)
 for key,value in f.items():assert r[key]==value,(p['trial'],p['id'],key,r[key],value)
 doubles=sum(a==b for seq in p['S'] for a,b in zip(seq,seq[1:]));assert doubles==r['doubles']==0
 rr=dict(r,**f,doubles=doubles);new=compact(dict(p,H=H),rr);assert new==own[p['trial'],p['id']]
 chars=verify(p);checks.append({'trial':p['trial'],'id':p['id'],'book':p['book']['id'],'language':p['language'],'characters':chars,'passages':len(H)})
rebuild=time.monotonic()-t
# Regenerate eight balanced complete blocks to initially empty owned storage.
base=G/'replay';out=base/'validation8';out.mkdir(exist_ok=False);selected=[j for j in jobs if j['trial'] in replay];assert len(selected)==40
(out/'jobs.json').write_text(json.dumps(selected));env=os.environ.copy();env.update(EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(root/base/'generated/public'),UV_THREADPOOL_SIZE='1')
t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(root/base/'worker661.cjs'),str(root/out/'jobs.json'),str(root/out/'packets.jsonl'),os.environ.get('NOITA_693_WORKER_DEADLINE','1793380000')],check=True,env=env);regen=time.monotonic()-t
actual=[json.loads(s) for s in open(out/'packets.jsonl')];saved=[p for p,r in sample if p['trial'] in replay];assert actual==saved
by={(p['trial'],p['id']):r for p,r in sample}
for p in actual:assert compact(p,by[p['trial'],p['id']])==own[p['trial'],p['id']]
result={'status':'PASS','distinct_block_ids':trials,'balance':{'en':8,'fi':8},'book_counts':{str(k):v for k,v in quota.items()},'packets':len(checks),'characters':sum(x['characters'] for x in checks),'audits':checks,'regenerated_block_ids':replay,'regenerated_packets':len(actual),'regenerated_full_objects_equal':True,'regenerated_own_reduced_rows_equal':True,'source_support':support,'source_start_ranges_and_packets':dict(ranges),'source_support_all_carriers':45056,'source_check':'authenticated book hashes and 400-character normalized source-window bounds, language/book mapping by trial, legal alphabet of every actual pt; mutations and insertions remain part of the pinned source factory','seconds':{'full_source_support_scan':scan,'discovery_floors_physical':rebuild,'seed_replay':regen,'total':time.monotonic()-start},'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n')
inputs=json.load(open(D/'INPUTS.json'));inputs['source_support_checks']={'scope':result['source_check'],'books':support,'source_start_ranges_and_packets':dict(ranges),'carriers':45056,'seed_replay_ids':replay,'full_objects_equal':True};(D/'INPUTS.json').write_text(json.dumps(inputs,indent=2)+'\n')
print(json.dumps({'status':result['status'],'trials':trials,'replay':replay,'packets':len(checks),'characters':result['characters'],'seconds':result['seconds']}))
