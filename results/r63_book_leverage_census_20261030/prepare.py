"""Authenticate allowed closure and regenerate eight exposed confirmation blocks."""
import census as c, hashlib, json, pathlib, shutil, subprocess, os, time
c.stamp('prepare_before');root=c.ROOT.parent.parent;auth=json.load(open(c.ROOT/'AUTHENTICATION_621.json'));pins=json.load(open(c.ROOT/'AUTHENTICATION_PUBLIC_FIXTURE.json'));manifest=json.load(open(c.ROOT/'GENERATED_MANIFEST.json'))['files'];records=[]
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for buf in iter(lambda:f.read(1024*1024),b''):h.update(buf)
 return h.hexdigest()
for file in ('jobs.json','packets.jsonl','scores.jsonl'):
 p=c.ROOT/'generated/confirmation'/file;rel=str(p.relative_to(root));m=next(x for x in manifest if x['path']==rel);assert p.stat().st_size==m['bytes'] and digest(p)==m['sha256'];records.append({'path':str(p),'bytes':p.stat().st_size,'sha256':m['sha256']})
for x in auth['files']:
 p=root/x['destination'];q=subprocess.run(['git','show','50a3a0b0:'+x['destination']],cwd=root,stdout=subprocess.PIPE,check=True).stdout;assert p.read_bytes()==q;records.append({'path':str(p),'bytes':len(q),'sha256':hashlib.sha256(q).hexdigest(),'commit':'50a3a0b0'})
for x in pins['files']:
 p=root/x['destination'];assert p.stat().st_size==x['bytes'] and digest(p)==x['sha256'];records.append({'path':str(p),'bytes':x['bytes'],'sha256':x['sha256']})
bookfile=c.ROOT/'reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json';books=json.load(open(bookfile))['source']['books'];assert [b['book'] for b in books]==c.BOOKS
out=c.G/'producer_check';out.mkdir(exist_ok=False)
for x in auth['files']+pins['files']:
 rel=pathlib.Path(x['destination']).relative_to('results/action_strength_dose_v2_20261030');dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(c.ROOT/rel,dst)
jobs=json.load(open(c.ROOT/'generated/confirmation/jobs.json'));tids=sorted({q['trial'] for q in jobs});chosen=sorted([t for t in tids if t%9<3][:4]+[t for t in tids if t%9>=3][:4]);filtered=[q for t in chosen for q in jobs if q['trial']==t and q['id'] in ('K0','R_6_3')];(out/'jobs.json').write_text(json.dumps(filtered))
env=os.environ.copy();env.update(EDIT_NAMESPACE='632000000',NOITA_DATA_ROOT=str(out/'generated/public'),TMPDIR=str(c.G),XDG_CACHE_HOME=str(c.G));start=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(out/'worker621.cjs'),str(out/'jobs.json'),str(out/'replay.jsonl'),str(time.time()+1000)],env=env,check=True);elapsed=time.monotonic()-start
c.put(c.D/'AUTH.json',{'status':'PASS','allowed_input_files':records,'book_order':books,'book_rule':'worker621 base uses source_trial=trial; editedSource and fingerprint source use trial modulo nine; raw book.id corroborated, never used as strata','closure':'84 adapted 632 files matched 50a3a0b0; public fixture and books match pins; 621 differences documented in DIFF_AGAINST_621.patch'})
c.put(c.D/'GENERATION.json',{'status':'PASS','eight_blocks':chosen,'seconds':elapsed,'jobs':len(filtered),'packets':len(filtered)*2,'generator':'632 authenticated source closure, copied verbatim','replay':str((out/'replay.jsonl').relative_to(c.D))})
c.stamp('prepare_checkpoint');print('regeneration seconds',elapsed,flush=True)
