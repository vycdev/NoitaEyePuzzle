"""Regenerate frozen public books and synthetic inputs, never an Eye call.

Run in an empty owned generated/lp1180 directory. Existing pinned inputs and
answers are verified and preserved. Timing/memory logs are historical receipts,
not byte-reproducible measurements. No fresh gate credit comes from replay.
"""
from lp1180_model import *
import urllib.request,unicodedata

def run(script,args,cap,tag):
 # Artifact regeneration may occur after the original researchdeadline. Use the
 # same standalone own-child supervisor, without resetting the scientific clock.
 log=G/f'logs/regenerate_{tag}.log';receipt=G/f'logs/regenerate_{tag}.monitor.json'
 assert not log.exists(),log
 with log.open('w') as f:subprocess.run([PY,str(ROOT/'scripts/m101_1175_limit.py'),'--cap',str(cap),'--memory',str(6*1024**3),'--mode','libproc','--receipt',str(receipt),'--',str(ROOT/script),*map(str,args)],stdout=f,stderr=subprocess.STDOUT,check=True)
 assert read(receipt)['reason']=='EXIT'

def books():
 for b in read(R/'SOURCES1180.json')['books']:
  p=ROOT/b['normalized']['path']
  if p.exists():assert pin(p)==b['normalized'];continue
  raw=urllib.request.urlopen(b['url'],timeout=25).read();s=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
  norm=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip();assert hashlib.sha256(norm.encode()).hexdigest()==b['normalized']['sha256'],'Public source version changed; exact frozen normalized bytes unavailable'
  p.write_text(norm);rp=ROOT/b['raw']['path']
  if hashlib.sha256(raw).hexdigest()==b['raw']['sha256']:rp.write_bytes(raw)
  else:print('Raw public wrapper changed; exact normalized body verified:',b['book'])

def preserve(p,x,expected):
 raw=(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==expected['sha256'],p
 if p.exists():assert p.read_bytes()==raw
 else:p.write_bytes(raw)

def packet(cfg,p,ns=None,rungs=False):
 tag=Path(p['answer']['path']).stem;ap=ROOT/p['answer']['path']
 if ap.exists():assert pin(ap)==p['answer']
 else:
  ip=G/f'inputs/build_{tag}.json';op=G/f'outputs/build_{tag}.json';write(ip,dict(cfg=cfg,seed=p['seed'],book=p['book'],tag=tag));run('scripts/lp1180_afsource.py' if cfg['family']=='AF' else 'scripts/lp1180_source_gac.py',[ip,op],240,'source_'+tag);assert pin(ap)==p['answer']
 a=read(ap);ip=ROOT/p['input']['path'];preserve(ip,dict(ct=a['ciphertext']),p['input'])
 if ns is not None:
  np=ROOT/p['null']['path']
  if not np.exists():
   spec=G/f'inputs/nullbuild_{tag}.json';write(spec,dict(parent=a['ciphertext'],seed=ns));run('scripts/lp1180_null.py',[spec,np],120,'null_'+tag)
  assert pin(np)==p['null']
 if rungs:
  for rung,rp in p['rungs'].items():
   sp=ROOT/rp['path'];preserve(sp,dict(config=cfg,ct=a['ciphertext'],crib=crib_for(rung,a)),rp)
 return a

def emit(tag,cfg,ct,crib=None,first_death=False,**kw):
 seal=R/f'SEAL_{tag}.json'
 if not seal.exists():return
 s=read(seal);p=ROOT/s['input']['path'];x=dict(config=cfg,ct=ct)
 if crib is not None:x['crib']=crib
 if first_death:x['first_death']=True
 x.update(kw,seconds=int(s['monitor']['cap_seconds'])-2);raw=(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==s['input']['sha256'],tag
 if p.exists():assert p.read_bytes()==raw
 else:p.write_bytes(raw)

def synthetic():
 books()
 if not (G/'independent.dylib').exists():run('scripts/lp1180_null.py',['build'],120,'native')
 dev=[('LP',R/'LP_PROBE1180.json',read(R/'LP_MODEL1180.json')),('LP_SHRUNK',R/'LP_SHRUNK_PROBE1180.json',read(R/'LP_SHRUNK_PILOT1180.json')['config']),('AF',R/'AF_PROBE1180.json',read(R/'AF_DEVELOPMENT_FREEZE1180.json')['model'])]
 for name,path,cfg in dev:
  p=read(path)['packet'];a=packet(cfg,p)
  for rung in ('NH24','R'):emit(name+'_probe_'+rung,cfg,a['ciphertext'],crib_for(rung,a))
 for name in ('LP','LP_SHRUNK','AF'):
  q=read(R/f'{name}_PILOT1180.json');cfg=q['config']
  for row in q['rows']:emit(f"{name}_pilot_{row['kind']}_{row['seed']-(1180600000 if name!='AF' else 1180600200)-(100 if row['kind']=='opening_conditioned' else 0)}",cfg,random_packet(row['seed'],row['kind']=='opening_conditioned'),first_death=True)
 cfg=read(R/'DECODER_FREEZE1180.json')['model']
 for stage,nbase in [('LADDER',1180150000),('GATE',1180460000 if cfg['family']=='AF' else 1180450000)]:
  for i,p in enumerate(read(R/f'{stage}_INPUT_SEAL1180.json')['packets']):
   a=packet(cfg,p,nbase+i,True)
   for rung in (('C24','C12','M24','R') if stage=='LADDER' else (read(R/'OWNER_GATE1180.json')['rung'],)):
    for isnull in (False,True):emit((f'ladder_{rung}_{i}' if stage=='LADDER' else f'gate_{i}')+('_null' if isnull else ''),cfg,read(ROOT/p['null']['path'])['ciphertext'] if isnull else a['ciphertext'],crib_for(rung,a))
 ext=R/'EXTENDED1180.json'
 if ext.exists():
  index=collections.Counter()
  for row in read(ext)['rows']:
   j=index[row['family']];index[row['family']]+=1;tag=f"extra_{row['family']}_{j:03d}_{row['kind']}";cfg=read(R/f"{row['family']}_MODEL1180.json");emit(tag,cfg,random_packet(row['seed'],row['kind']=='opening_conditioned'),first_death=True)
 print('Frozen public books, source answers, probes, pilots, ladder/gate and extension synthetic inputs regenerated/verified. No Eye input or call.')
if __name__=='__main__':
 assert len(sys.argv)==2 and sys.argv[1] in ('books','synthetic')
 books() if sys.argv[1]=='books' else synthetic()
