import instrument623 as I,oracle623 as O
import json,pathlib,hashlib,time,datetime,subprocess,os,sys,shutil,collections
D=I.D;G=I.G;ROOT=I.ROOT
sys.path.insert(0,str(ROOT/'results/lf4_k0_fresh_replication_20261030'))
import counters570 as slow
def pins():
 failures=[]
 for x in json.loads((D/'INPUTS.json').read_text())['files']:
  p=ROOT/x['path']
  if not p.exists() or p.stat().st_size!=x['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=x['sha256']:failures.append(x['path'])
 assert not failures,failures
 for name,hashval in [('jobs.json','7c8f07ebe2f015e2473f8b0c001b52a16b47d96819e59769db3b61ea2fff9b7a'),('packets.jsonl','cc910d763dbade16e877e6992eae814d5dfd4060060c074b63217f1eef8af022'),('scores.jsonl','5fb0d1c479fd065cc9b0cd0e10490905b7d97eebe6b1467462674a51b39fa1c5')]:
  p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main')/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==hashval
 return len(json.loads((D/'INPUTS.json').read_text())['files'])
def freeze():
 I.clock('freeze_before');n=pins();assert json.loads((D/'CONTROLS.json').read_text())['status']=='PASS' and json.loads((D/'POWER.json').read_text())['exact_power']>=.8
 files=['INPUTS.json','worker623.cjs','machines582.cjs','instrument623.py','oracle623.py','run623.py','ORACLE_CERTIFICATE.json','CONTROLS.json','POWER.json']
 I.save(D/'FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_pins=n,files={f:hashlib.sha256((D/f).read_bytes()).hexdigest() for f in files},protocol={'pilot_base':623010000,'pilot_n':16,'main_base':623110000,'main_n':128,'thresholds':[23,25,27],'primary':'one-sided exact McNemar p <= .05 at 23; zero discordance p=1','model':'unchanged 582 TB3/A+BE3, K0 and LF4-TC6; shared source/key core, cyclic pinned nine-book quotas','discovery':'582 dual canonical detectors','floors':'P18 extras13 closure69 NC119 triangle and zero global conflicts; offset4 descriptive','corner':'S2 45..95, lag1-4 <=6/144, lag5-8 >=8/144 using opportunities','nulls':'No own-null comparison in this threshold comparison','reserve_seconds':1200}))
 I.clock('freeze_complete')
def checkfreeze():
 f=json.loads((D/'FREEZE.json').read_text());assert all(hashlib.sha256((D/k).read_bytes()).hexdigest()==v for k,v in f['files'].items());pins()
def gen(stage,base,n):
 g=G/stage;g.mkdir();jobs=[dict(id=a,trial=t,stage=stage) for t in I.balanced(base,n) for a in ('K0','LF4_TC6')];(g/'jobs.json').write_text(json.dumps(jobs));node(g/'jobs.json',g/'packets.jsonl');return load(g/'packets.jsonl')
def node(jobs,out):
 env=os.environ.copy();env.update(EDIT_NAMESPACE='582000000',NOITA_DATA_ROOT=str(ROOT),TMPDIR=str(G/'tmp'),PYTHONDONTWRITEBYTECODE='1');subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e','require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)',str(D/'worker623.cjs'),str(jobs),str(out),str(I.START.timestamp()+I.CAP-1200)],cwd=ROOT,env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def load(p):return [json.loads(x) for x in p.read_text().splitlines() if x]
def physical(q):
 for a,b in zip(q['pt'],q['S']):assert O.physical(q['key'],a)==b and O.physical(q['key'],b,True)==a
 return sum(map(len,q['pt']))
def validation(qs,rows,stage):
 start=time.monotonic();by={(q['trial'],q['id']):q for q in qs};row={(r['trial'],r['id']):r for r in rows};selected=[]
 for lang in ('en','fi'):
  selected += sorted({q['trial'] for q in qs if q['language']==lang})[:4]
 assert len(selected)==8
 chars=sum(physical(q) for q in qs); slow_n=0; witness_n=0
 for trial in selected:
  for arm in ('K0','LF4_TC6'):
   q=by[trial,arm];r=row[trial,arm];v=slow.count(q['S'],q['H']);l=O.literal(q)
   for a,b in [('passages','passages'),('extras','extras'),('offset','max_offsets'),('noncommuting','noncommuting'),('support','triangle_agreements'),('conflicts','triangle_failures')]:assert r[a]==v[b],(a,r[a],v[b])
   assert (r['closures']>=69)==(v['closures']>=69) and (r['closure_status']=='UNKNOWN')==(v['closure_status']=='UNKNOWN');assert (r['support'],r['conflicts'])==(l['support'],l['conflicts'])
   if r['support'] in (23,24,25,26) and not r['conflicts']:assert any(w[-1]==r['support'] for w in r['witnesses']);witness_n+=1
   slow_n+=1
 target=G/(stage+'_replay');target.mkdir();jobs=[dict(id=a,trial=t,stage=stage) for t in selected for a in ('K0','LF4_TC6')];(target/'jobs.json').write_text(json.dumps(jobs));node(target/'jobs.json',target/'packets.jsonl');re=load(target/'packets.jsonl');assert all(q==by[q['trial'],q['id']] for q in re);assert all(I.measure(q)==row[q['trial'],q['id']] for q in re)
 rebuilt=I.aggregate(json.loads(json.dumps(rows)));assert rebuilt==I.aggregate(rows) and I.render(rebuilt)==I.render(I.aggregate(rows))
 return dict(chars=chars,slow_carriers=slow_n,regenerated_carriers=len(re),threshold_changing_packets=witness_n,seconds=time.monotonic()-start)
def stage(name,base,n):
 I.clock(name+'_before');checkfreeze();start=time.monotonic();qs=gen(name,base,n);assert len(qs)==2*n
 by={(q['trial'],q['id']):q for q in qs};trials=sorted({q['trial'] for q in qs});assert len(trials)==n and len(by)==2*n
 books=collections.defaultdict(collections.Counter)
 for trial in trials:
  a,b=by[trial,'K0'],by[trial,'LF4_TC6'];assert a['pt']==b['pt'] and a['source_hash']==b['source_hash'] and a['language']==b['language'] and a['book']==b['book'];assert all(a['key'][k]==b['key'][k] for k in ('deck','read','S'));books[a['language']][str(a['book']['id'])]+=1
 assert sum(books['en'].values())==sum(books['fi'].values())==n//2 and len(books['en'])==3 and len(books['fi'])==6
 assert all(max(c.values())-min(c.values())<=1 for c in books.values())
 rows=[I.measure(q) for q in qs];out=I.aggregate(rows);I.save(G/name/'rows.json',rows);I.save(D/(name.upper()+'_TABLES.json'),out);(D/(name.upper()+'_TABLE.md')).write_text(I.render(out));duration=time.monotonic()-start
 validation_start=time.monotonic();val=validation(qs,rows,name)
 # Independent serialized report rebuilding, in empty storage, before the gate.
 rebuild=G/(name+'_report_rebuild');rebuild.mkdir();rr=I.aggregate(json.loads((G/name/'rows.json').read_text()));I.save(rebuild/'tables.json',rr);(rebuild/'table.md').write_text(I.render(rr));assert json.loads((rebuild/'tables.json').read_text())==json.loads((D/(name.upper()+'_TABLES.json')).read_text()) and (rebuild/'table.md').read_text()==(D/(name.upper()+'_TABLE.md')).read_text()
 val['seconds']=time.monotonic()-validation_start
 val.update(source_core_pairs_checked=n,book_quotas=books,report_rebuild='canonical JSON and byte-identical Markdown',status='PASS');I.save(D/(name.upper()+'_VALIDATION.json'),val);I.clock(name+'_complete');return duration,val
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='freeze':freeze()
 elif mode=='pilot':
  sec,val=stage('pilot',623010000,16);forecast=2*(sec*8+val['seconds'])+1200;now=(datetime.datetime.now(datetime.timezone.utc)-I.START).total_seconds();status='PASS' if forecast<5400 and forecast<I.CAP-now else 'BUDGET_STOP';I.save(D/'PILOT_GATE.json',dict(status=status,pilot_seconds=sec,validation_seconds=val['seconds'],forecast_with_reserve=forecast));print(status,forecast)
 elif mode=='main':
  assert json.loads((D/'PILOT_GATE.json').read_text())['status']=='PASS';stage('main',623110000,128)
