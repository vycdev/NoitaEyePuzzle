import collections,json,os,pathlib,shutil,subprocess,sys,time
import consumer720 as c
import reference720 as ref
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';S=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030');sys.path[:0]=[str(S),str(S/'reused611')]
import audit720 as audit
from physical720 import verify
from datetime import datetime,timezone
def stage(name):
 now=datetime.now(timezone.utc);assert now<datetime(2026,10,30,16,1,31,tzinfo=timezone.utc), "delivery reserve reached"
 with (D/"CLOCK.jsonl").open("a") as f:f.write(json.dumps({"stage":name,"utc":now.isoformat()})+"\n")
def save(name,o):(D/name).write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
stage('census_and_physical');ids=json.loads((D/'PILOT.json').read_text())['blocks'][:16];sample=[];small=[];chars=0;t=time.monotonic()
with (S/'generated/main/packets.jsonl').open() as pf,(S/'generated/main/rows.jsonl').open() as rf,(G/'groups.jsonl').open('w') as out:
 for pl,rl in zip(pf,rf,strict=True):
  p=json.loads(pl);r=json.loads(rl);assert (p['id'],p['trial'])==(r['id'],r['trial']);a=collections.Counter(w['length'] for w in p['H']);b=c.histogram(p['H']);assert a==b and {str(k):v for k,v in a.items()}==r['passage_histogram'] and sum(a.values())==r['passages']
  chars+=verify(p)
  x=dict(trial=p['trial'],arm=p['id'],language=p['language'],book=p['book']['id'],corner=r['group_corner'],hist=dict(a));small.append(x);out.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
  if p['trial'] in ids:sample.append((p,r))
assert len(small)==45056 and chars==45056*1027 and len(sample)==80
save('CENSUS.json',{'status':'PASS','packets':len(small),'characters_physical_encode_decode':chars,'histogram_routes_saved_fields_equal':True,'seconds':time.monotonic()-t})
stage('consumer');t=time.monotonic();s=c.summary(small);b=c.bootstrap(small);m=c.markdown(s,b);(D/'TABLES.json').write_text(json.dumps(s,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');save('BOOTSTRAP.json',b);(D/'TABLES.md').write_text(m);save('CONSUMER.json',{'seconds':time.monotonic()-t,'draws':2000})
stage('independent_reconstruction');t=time.monotonic();assert s==ref.reference(small) and b==ref.reference_boot(small) and m==ref.reference_markdown(s);save('RECONSTRUCTION.json',{'status':'PASS','all_json_and_markdown_cells_equal':True,'seconds':time.monotonic()-t})
stage('discovery');t=time.monotonic();details=[]
for p,r in sample:
 h=audit.slow_detect(p['S']);assert h==p['H'];assert c.histogram(h)==collections.Counter(x['length'] for x in h)
 f=audit.slow_floors(p['S'],h);hit,opp=audit.slow_lags(p['S']);assert all(r[k]==v for k,v in f.items()) and r['lag_counts']==hit and r['opportunities']==opp and r['S2']==sum(hit[:32]) and r['occupancy_1_4']==sum(hit[:4])/sum(opp[:4]) and r['occupancy_5_8']==sum(hit[4:8])/sum(opp[4:8]);corner=f['joint'] and 45<=sum(hit[:32])<=95 and sum(hit[:4])/sum(opp[:4])<=6/144 and sum(hit[4:8])/sum(opp[4:8])>=8/144;assert corner==r['group_corner'];details.append({'trial':p['trial'],'arm':p['id'],'corner':corner,'lengths':sorted(x['length'] for x in h)})
save('DISCOVERY.json',{'status':'PASS','blocks':ids,'packets':len(details),'corners':sum(x['corner'] for x in details),'seconds':time.monotonic()-t,'details':details})
stage('regeneration');t=time.monotonic();base=G/'final_factory';base.mkdir();shutil.copy(S/'worker661.cjs',base);shutil.copytree(S/'reused611',base/'reused611');shutil.copytree(S/'generated/public',base/'public');jobs=json.loads((S/'generated/main/jobs.json').read_text());chosen=[j for j in jobs if j['trial'] in ids[:8]];(base/'jobs.json').write_text(json.dumps(chosen));env=os.environ.copy();env.update(EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(base/'public'),TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1');subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(base/'worker661.cjs'),str(base/'jobs.json'),str(base/'packets.jsonl'),str(time.time()+1800)],check=True,env=env)
regenerated=[json.loads(x) for x in (base/'packets.jsonl').open()];original=[p for p,r in sample if p['trial'] in ids[:8]];assert regenerated==original and len(original)==40;save('REGENERATION.json',{'status':'PASS','blocks':ids[:8],'packets':40,'complete_object_equality':True,'seconds':time.monotonic()-t})
