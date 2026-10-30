import census as c,collections,hashlib,json,os,pathlib,shutil,subprocess,time,datetime
c.stamp('authentication_before');start=time.monotonic()
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
manifest=json.load(open(c.ROOT/'GENERATED_MANIFEST.json'))['files']; pins=[]
for name in ('jobs.json','packets.jsonl','rows.jsonl'):
 p=c.ROOT/'generated/main'/name;m=next(x for x in manifest if x['path'].endswith('/generated/main/'+name));assert p.stat().st_size==m['bytes'] and sha(p)==m['sha256'];pins.append({'path':str(p),'bytes':m['bytes'],'sha256':m['sha256']})
checkpoint=json.load(open(c.ROOT/'MAIN_CHECKPOINT.json'));assert checkpoint['n']['R_6_3']==checkpoint['n']['K0']==4096 and checkpoint['packets']==16384
T,P=c.load();allocation=collections.Counter((P[t,'R_6_3']['language'],P[t,'R_6_3']['book']['id']) for t in T)
assert sum(n for (l,b),n in allocation.items() if l=='en')==2048
assert sum(n for (l,b),n in allocation.items() if l=='fi')==2048
# The main worker calls source_trial=trial, while source.cjs uses editedSource's trial modulo 9;
# packet book metadata separately corroborates the source identity.
source=(c.ROOT/'reused611/vendor/results/marathon31_delayed_commit_20261030/source.cjs').read_text();worker=(c.ROOT/'worker621.cjs').read_text();assert 'source_trial:trial' in worker and 'Books.load()[q.source_trial%9]' in source
c.put(c.D/'AUTH.json',{'status':'PASS','pins':pins,'blocks':len(T),'carriers':len(P),'allocation':{str(k):v for k,v in allocation.items()},'source_rule':'worker supplies source_trial=trial; source.cjs indexes nine books by source_trial modulo nine; all packet book IDs checked as separate route','seconds':time.monotonic()-start})
c.stamp('authentication_checkpoint')
chosen=[next(t for t in T if t%9==i) for i in range(9)]
while sum(t%9<3 for t in chosen)<6:chosen.append(next(t for t in T if t not in chosen and t%9<3))
assert len(chosen)==12
slowblocks=chosen[:]
while sum(t%9>=3 for t in slowblocks)<8:slowblocks.append(next(t for t in T if t not in slowblocks and t%9>=3))
while sum(t%9<3 for t in slowblocks)<8:slowblocks.append(next(t for t in T if t not in slowblocks and t%9<3))
assert len(slowblocks)==16 and len(set(slowblocks))==16
regen=[t for t in slowblocks if t%9<3][:4]+[t for t in slowblocks if t%9>=3][:4]
# Owned clean copy of generator closure and public books.
out=c.G/'factory_rerun';out.mkdir(exist_ok=False);shutil.copytree(c.ROOT/'reused611',out/'reused611');shutil.copyfile(c.ROOT/'worker621.cjs',out/'worker621.cjs');shutil.copytree(c.ROOT/'generated/public',out/'generated/public')
jobs=json.load(open(c.ROOT/'generated/main/jobs.json'));subset=[j for t in regen for j in jobs if j['trial']==t and j['id'] in ('R_6_3','K0')];(out/'jobs.json').write_text(json.dumps(subset));env=os.environ.copy();env.update(EDIT_NAMESPACE='644000000',NOITA_DATA_ROOT=str(out/'generated/public'),TMPDIR=str(c.G),XDG_CACHE_HOME=str(c.G),UV_THREADPOOL_SIZE='1')
t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(out/'worker621.cjs'),str(out/'jobs.json'),str(out/'replay.jsonl'),str(time.time()+1800)],check=True,env=env);reg=time.monotonic()-t
replay=[json.loads(x) for x in open(out/'replay.jsonl')];assert len(replay)==24 and all(p==P[p['trial'],p['id']] for p in replay)
t=time.monotonic();rows=[]
for trial in chosen:
 for arm in c.ARMS:
  p=P[trial,arm];c.nullcheck(p,P[trial,'R_6_3']) if arm.endswith('_NULL') else c.physical(p)
  r=c.measure(p);assert c.lags2(p['S'])==(r['lag_hits'],r['lag_opportunities']);rows.append(r)
recount=time.monotonic()-t
t=time.monotonic();assert c.discover(P[chosen[0],'R_6_3']['S'])==P[chosen[0],'R_6_3']['H'];slow=time.monotonic()-t
# Measure complete 4096 writer and bootstrap path, including a rebuild.
fx=json.loads((c.G/'fixtures/full4096/tables.json').read_text());dummy=[]
for b,v in fx['books'].items():
 for i in range(v['n']):
  for j,a in enumerate(c.ARMS):dummy.append(dict(trial=int(b)*10000+i,language=v['language'],book=int(b),id=a,C5=(i+j)%3==0,J5=False,S2=60))
t=time.monotonic();x=c.writer(dummy,c.G/'pilot_full');y=c.writer(json.loads(json.dumps(dummy)),c.G/'pilot_rebuild');assert x==y;writer=time.monotonic()-t
t=time.monotonic();bb=c.bootstrap(dummy);c.put(c.G/'pilot_boot.json',bb);assert c.bootstrap(dummy)==bb;bootstrap=time.monotonic()-t
# Account for serialized reread and separate rational/full-table consumer with measured writer proxy, conservatively doubled in the forecast.
forecast=2*(recount*4096/12+slow*48+reg+writer+bootstrap+writer)+1200
elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T11:01:17+00:00')).total_seconds()
status='PASS' if forecast<=5400 and forecast<=7200-elapsed else 'UNPOWERED_RUNTIME'
c.put(c.D/'PILOT.json',{'status':status,'pilot_blocks':chosen,'slow_blocks_preselected':slowblocks,'regeneration_blocks':regen,'regeneration_packets':24,'components_seconds':{'recount_physical_full_lag2_12_blocks':recount,'literal_discovery_one':slow,'regenerate_eight':reg,'writer_and_rebuild_4096':writer,'bootstrap_two_runs':bootstrap},'forecast_seconds_with_1200_reserve':forecast,'projection':'2*(scaled all-carrier recount plus 48 literal discoveries plus regeneration plus measured writer+rebuild and double bootstrap plus additional measured writer/rebuild proxy) + 1200s','elapsed':elapsed})
c.stamp('pilot_checkpoint');print(json.dumps({'status':status,'forecast':forecast,'components':[recount,slow,reg,writer,bootstrap]}),flush=True)
assert status=='PASS'
