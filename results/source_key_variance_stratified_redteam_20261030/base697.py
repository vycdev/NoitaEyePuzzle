"""Owned step697 I/O, authentication and legal design audit; no outcome reducers."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[_k]='1'
import json, pathlib, hashlib, datetime, time, subprocess, shutil, math
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
B=ROOT/'results/source_key_variance_stratified_20261030'; MAIN=B/'generated/factory/main'
ORIGIN=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle'); F=G/'factory'
COMMIT='1fff7f9c'; START=datetime.datetime.fromisoformat('2026-10-30T12:09:12+00:00')
LANGS=('en','fi'); ARMS=('K0','R_6_3'); VIEWS=ARMS+('R_minus_K0',)
METRICS=('J5','C5','S2','E8'); COMPONENTS=('total','source','key','interaction')
FIELDS=('kind','d','deck','read','S','actions','guard','spare','output_class_F')
ALPHABETS={'en':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','fi':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '}
def load(p): return json.loads(pathlib.Path(p).read_text())
def rows(p):
 with pathlib.Path(p).open() as f:
  for s in f:
   if s.strip(): yield json.loads(s)
def save(p,x):
 p=pathlib.Path(p); p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def sha(b): return hashlib.sha256(b).hexdigest()
def jsha(x): return sha(json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode())
def pin(p):
 p=pathlib.Path(p);b=p.read_bytes();return {'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':sha(b)}
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();left=14400-elapsed
 q={'stage':stage,'utc':now.isoformat(),'charged_awake_seconds':elapsed,'remaining_seconds':left}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(json.dumps(q),flush=True)
 assert left>(0 if delivery else 1500),'HARD_CAP_OR_DELIVERY_RESERVE'
 return left

def compare(a,b,p='',errors=None):
 if errors is None:errors=[]
 if isinstance(a,dict):
  assert isinstance(b,dict) and a.keys()==b.keys(),(p,'keys',set(a)^set(b))
  for k in a:compare(a[k],b[k],p+'/'+str(k),errors)
 elif isinstance(a,list):
  assert isinstance(b,list) and len(a)==len(b),(p,'length')
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,p+'/'+str(i),errors)
 elif isinstance(a,float):
  assert isinstance(b,(float,int)) and math.isclose(a,b,abs_tol=2e-9,rel_tol=2e-10),(p,a,b)
  errors.append(abs(a-b))
 else: assert a==b,(p,a,b)
 return errors

def authenticate():
 clock('stage1_authentication_before'); t=time.monotonic(); receipts=[]
 listing=subprocess.check_output(['git','ls-tree','-r','--name-only',COMMIT,'--',str(B.relative_to(ROOT))],cwd=ROOT,text=True).splitlines()
 for rel in listing:
  p=ROOT/rel;b=p.read_bytes();historical=subprocess.check_output(['git','show',COMMIT+':'+rel],cwd=ROOT)
  assert b==historical,rel;receipts.append(pin(p))
 manifest=load(B/'GENERATED_MANIFEST.json'); manifest=manifest['files']
 names=['sources.json','keys.json','cells.json','packets.jsonl','rows.jsonl','failures.json','PLAN.json','bootstrap_all.json']
 generated=[]
 for name in names:
  p=MAIN/name;r=next(r for r in manifest if r['path']==str(p.relative_to(ROOT)));assert pin(p)==r;generated.append(r)
 # Authenticate all inherited byte pins, including books, before making an owned mirror.
 a=load(B/'AUTHENTICATION.json'); F.mkdir(exist_ok=False)
 for r in a['implementation']+a['books']:
  data=(ORIGIN/r['source']).read_bytes();assert sha(data)==r['sha256'] and len(data)==r['bytes'],r['source']
  if r in a['implementation']:
   assert data==subprocess.check_output(['git','show',a['commit644']+':'+r['source']],cwd=ROOT)
  dest=D/r['owned'];dest=F/dest.relative_to(D/'generated/factory');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
 for rel,before,after in [('worker621.cjs','[644000000,...tags]','[Number(process.env.KEY_NAMESPACE||679300000),...tags]'),('reused611/vendor/results/marathon31_delayed_commit_20261030/source.cjs','module.exports={packet,forks};','module.exports={packet,forks,editedSource};')]:
  p=F/rel;s=p.read_text();assert s.count(before)==1;p.write_text(s.replace(before,after))
 # This driver is explicitly shared generation/canonical discovery, never an own reducer.
 shutil.copyfile(B/'factory679.cjs',F/'factory679.cjs')
 closure=[]
 for r in load(B/'DEPENDENCY_CLOSURE.json')['runtime_modules']:
  rel=pathlib.Path(r['path']).relative_to(B.relative_to(ROOT)/'generated/factory');p=F/rel
  assert sha(p.read_bytes())==r['sha256'] and p.stat().st_size==r['bytes'];closure.append(pin(p))
 for r in load(B/'FREEZE.json')['files']:assert pin(ROOT/r['path'])==r
 save(D/'AUTHENTICATION.json',{'status':'PASS','commit679':subprocess.check_output(['git','rev-parse',COMMIT],text=True).strip(),'committed_files':receipts,'main_generated':generated,'closure':closure,'books':a['books'],'implementation_count':len(a['implementation']),'seconds':time.monotonic()-t})
 clock('stage1_authentication_checkpoint')

def permutation(p,n=83): assert len(p)==n and sorted(p)==list(range(n))
def legal(sources,keys,packets,cells=None):
 sm={(s['q']['language'],s['q']['row']):s for s in sources};km={(k['q']['language'],k['q']['column']):k for k in keys}
 assert len(sm)==len(sources) and len(km)==len(keys)
 for (l,i),s in sm.items():
  z=s['source'];assert z['alphabet']==ALPHABETS[l]
  assert all(type(x)==int and 0<=x<len(z['alphabet']) for b in z['pt'] for x in b)
  assert s['source_hash']==jsha({'pt':z['pt'],'alphabet':z['alphabet']});assert s['complete_source_hash']==jsha(z)
 for (l,j),k in km.items():
  assert k['core_hash']==jsha(k['core']);assert k['common_deck_hash']==jsha(k['core']['deck'])
  for a in ARMS:
   z=k['arms'][a];A=len(ALPHABETS[l]);assert len(z['read'])==len(z['actions'])==A
   assert len(set(z['read']))==A and all(0<=p<83 for p in z['read'])
   for p in [z['deck'],z['S'],*z['actions']]:permutation(p)
   assert z['deck']==k['core']['deck'];assert k['hashes'][a]==jsha({f:z[f] for f in FIELDS});assert k['complete_key_hashes'][a]==jsha(z)
 seen=set()
 for p in packets:
  id=(p['language'],p['row'],p['column'],p['arm']);assert id not in seen;seen.add(id);l,i,j,a=id;s=sm[l,i];k=km[l,j]
  assert p['pt']==s['source']['pt'] and p['key']==k['arms'][a],id
  expect={'source_hash':s['source_hash'],'complete_source_hash':s['complete_source_hash'],'scientific_key_hash':k['hashes'][a],'complete_key_hash':k['complete_key_hashes'][a],'core_hash':k['core_hash'],'common_deck_hash':k['common_deck_hash'],'source_seed':s['q']['seed'],'key_seed':k['q']['seed'],'source_label':s['q']['label'],'key_label':k['q']['label'],'status':'ACCEPTED'}
  for f,x in expect.items():assert p[f]==x,(id,f)
  if cells is not None:
   c=cells[len(seen)-1];assert all(p[f]==x for f,x in c.items())
 return {'sources':len(sm),'cores':len(km),'arm_keys':2*len(km),'packets':len(seen),'source_scientific_ids':sorted({s['source_hash'] for s in sources}),'core_ids':sorted({k['core_hash'] for k in keys}),'arm_scientific_ids':sorted({k['hashes'][a] for k in keys for a in ARMS})}

def audit():
 clock('stage1_design_before');s=load(MAIN/'sources.json');k=load(MAIN/'keys.json');p=list(rows(MAIN/'packets.jsonl'));c=load(MAIN/'cells.json');z=legal(s,k,p,c)
 assert (z['sources'],z['cores'],z['arm_keys'],z['packets'])==(8,64,128,512)
 assert len(z['source_scientific_ids'])==8 and len(z['core_ids'])==64 and len(z['arm_scientific_ids'])==128
 assert {(x['language'],x['row'],x['column'],x['arm']) for x in p}=={(l,i,j,a) for l in LANGS for i in range(4) for j in range(32) for a in ARMS}
 plan=load(B/'PROTOCOL.json');assert load(MAIN/'PLAN.json')==plan['designs']['main'];assert load(MAIN/'failures.json')==[]
 history=[]
 for x in s:
  l=x['q']['language'];i=x['q']['row'];assert x['q']==plan['designs']['main']['specs'][l]['sources'][i]
  z0=x['source'];assert z0['structural_attempts']==len(z0['rejected_plans'])+1
  history.append({'q':x['q'],'book':z0['book'],'attempts':z0['structural_attempts'],'rejections':z0['rejections'],'complete_history_sha256':jsha(z0),'scientific_sha256':x['source_hash']})
 for x in k:assert x['q']==plan['designs']['main']['specs'][x['q']['language']]['keys'][x['q']['column']]
 import collections
 quotas={l:dict(collections.Counter(str(x['source']['book']['id']) for x in s if x['q']['language']==l)) for l in LANGS}
 for l in LANGS:assert quotas[l]=={b:n for b,n in plan['main_book_quotas'][l].items() if n}
 save(D/'DESIGN_AUDIT.json',{'status':'PASS','objects':z,'paired_cells':256,'quotas':quotas,'sources':history,'metadata_is_not_identity':True,'legal_cross_language_common_key':False})
 clock('stage1_legal_design_checkpoint')

def regenerate(name,selected):
 clock(name+'_regeneration_before');folder=F/name;folder.mkdir(exist_ok=False)
 p=load(B/'PROTOCOL.json')['designs']['main'];p['selected_cells']=selected;save(folder/'PLAN.json',p)
 e=os.environ.copy();e.update(EDIT_NAMESPACE=str(p['source_namespace']),KEY_NAMESPACE=str(p['key_namespace']),NOITA_DATA_ROOT=str(F/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 for x in ['tmp','cache']:(G/x).mkdir(exist_ok=True)
 t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(F/'factory679.cjs'),str(folder)],env=e,cwd=ROOT,check=True,timeout=clock(name+'_node_before')-1500)
 for n in ['sources.json','keys.json','failures.json']:assert load(folder/n)==load(MAIN/n),n
 old={(p['language'],p['row'],p['column'],p['arm']):p for p in rows(MAIN/'packets.jsonl')}
 for p0 in rows(folder/'packets.jsonl'):assert p0==old[p0['language'],p0['row'],p0['column'],p0['arm']]
 return folder,time.monotonic()-t
if __name__=='__main__':
 authenticate();audit()
