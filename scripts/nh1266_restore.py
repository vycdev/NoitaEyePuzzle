"""Regenerate exact owned input packets from public corpora and committed seeds.

Never writes another step's storage and never opens retained answer files.
It does not rerun any fit or overwrite scientific receipts.
"""
from nh1266_puzzle import *
import html,urllib.request

def serial(x):return (json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
def ensure_packet(p,expected):
 assert sha(serial(p))==expected['sha256'],('REGENERATED_INPUT_MISMATCH',expected['path'])
 dest=ROOT/expected['path'];assert dest.is_relative_to(G/'inputs')
 if dest.exists():assert pin(dest)==expected
 else:write(dest,p);assert pin(dest)==expected
 return expected['path']

def source_body(b):
 original=ROOT/b['body']['path']
 if original.exists():assert pin(original)==b['body'];return read(original)
 # Missing old-step bodies are restored into OWNED storage, never old clones.
 dest=G/'replay/sources'/('body_'+sha(b['url'].encode())[:20]+'.json')
 if not dest.exists():
  assert '--fetch-sources' in sys.argv,('PUBLIC_SOURCE_MISSING: rerun with --fetch-sources',b['url'])
  raw=urllib.request.urlopen(urllib.request.Request(b['url'],headers={'User-Agent':'NoitaEyePuzzle public prose input replay'}),timeout=25).read();rp=dest.with_suffix('.raw');rp.parent.mkdir(parents=True,exist_ok=True);rp.write_bytes(raw);s=raw.decode('utf-8-sig')
  if b['language']=='EN':
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;ps=[v for v in re.split(r'\n\s*\n',s[lo.end():hi.start()]) if len(v)>200 and len(v.split())>35]
  else:
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];ps=[v for v in ps if len(v)>160 and len(v.split())>25]
  write(dest,ps)
 assert pin(dest)['sha256']==b['body']['sha256'],('PUBLIC_SOURCE_BODY_CHANGED',b['url'])
 if original.is_relative_to(G):
  original.parent.mkdir(parents=True,exist_ok=True);original.write_bytes(dest.read_bytes());assert pin(original)==b['body']
 return read(dest)

def corpus_for(catalog):
 books=read(ROOT/catalog)['books'];cache={}
 def cp(lang,role):
  if (lang,role) in cache:return cache[lang,role]
  out=[]
  for b in books:
   if b['language']!=lang or (b.get('role') is not None and b['role']!=role):continue
   ps=[]
   for para in source_body(b):
    s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
    if len(s)>=140:ps.append(s)
   assert ps;out.append((b.get('id',b.get('book')),ps))
  assert len(out)==2;cache[lang,role]=out;return out
 return cp

def with_corpus(cp,fn):
 old=model.corpus;model.corpus=cp
 try:return fn()
 finally:model.corpus=old

def main():
 assert shutil.disk_usage(ROOT).free>=6*1024**3,'DISK_BELOW6GIB'
 # Current public bodies are verified even if every input already exists.
 cp=corpus_for('results/tchorizon_1266_20261110/SOURCES1266.json');model.corpus=cp
 for lang in ('EN','FI'):
  for role in ('pilot','cohort'):cp(lang,role)
 restored=[];base0=None;ans0=None
 rt=read(R/'ROUNDTRIPS1266.json')['rows']
 for i in range(10):
  p,ans=plant('EN' if i<5 else 'FI',1266000001000+i,0,30,'K');restored.append(ensure_packet(p,rt[i]['input']))
  if i==0:base0,ans0=p,ans
 # Exact reset and post-update timing faults used by the controls.
 bad=[r[:] for r in base0['ciphertext']];bad[0][0]=next(v for v in range(83) if v not in bad[0][:2]);post=[];rs=model.banks(83,27)
 for text in ans0['plaintext']:
  deck=[ans0['q'].index(v) for v in range(83)];rr=[]
  for x in text:
   deck=deck[1:]+deck[:1]
   for u,v in model.canonical_tape(ans0['T'][x]):deck[u],deck[v]=deck[v],deck[u]
   rr.append(deck[rs[x]])
  post.append(rr)
 for row,ct in zip(read(R/'FAULTS1266.json')['rows'],(bad,post)):restored.append(ensure_packet(dict(base0,ciphertext=ct),row['input']))
 for i,row in enumerate(read(R/'TINY1266.json')['rows']):
  n=row['check']['n'];a=row['check']['a'];rng=random.Random(1266000002000+i);key=model.uniform_key(1266000002100+i,n,a);text=[[rng.randrange(a) for _ in range(14+i)],[rng.randrange(a) for _ in range(16+i)]];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_actions={'0':key['T'][0]},cap=180,copies=[]);restored.append(ensure_packet(p,row['input']))
 # Rebuild all actual fresh plant/shuffle/null inputs from committed plans.
 for rp in sorted(R.glob('INPUTS_*.json')):
  cases=read(rp)['cases'];packets={};plants=[]
  for c in cases:
   if c['type']!='plant':continue
   if c['tag'].startswith('W5_'):
    from nh1266_width import wide_module
    m=wide_module();p,ans=m.plant(c['language'],c['seed'],role='pilot',kind='S3',support=5);p.update(crib=ans['plaintext'],fixed_actions={'0':ans['T'][0]},cap=600,support=5)
   else:p,ans=plant(c['language'],c['seed'],c['k'],600,'T',c.get('role','pilot'))
   restored.append(ensure_packet(p,c['input']));packets[c['input']['path']]=p;plants.append(p)
  for c in cases:
   if c['type']=='shuffle':
    p=packets[c['reference']['path']];text=[r[:] for r in p['crib']];rng=random.Random(c['seed']+10000)
    for r in text:rng.shuffle(r)
    restored.append(ensure_packet(dict(p,crib=text,copies=[]),c['input']))
   elif c['type']=='null':
    idx=int(c['tag'].rsplit('null',1)[1]);p,cert=model.matched_null(plants[0 if idx==0 else 2],1266000050100+idx);restored.append(ensure_packet(p,c['input']));assert sha(serial(cert))==c['certificate']['sha256'];dest=ROOT/c['certificate']['path']
    if not dest.exists():write(dest,cert)
 # Stage1 uses only the two explicitly allowed old1260 graded plants. Rebuild
 # their inputs and q from PUBLIC generation seeds, not their answer files.
 oldcp=corpus_for('results/tcnames_1260_20261110/SOURCES1260.json');oldcases=read(ROOT/'results/tcnames_1260_20261110/INPUTS_pilot26.json')['cases'];oldindex={c['tag']:i for i,c in enumerate(oldcases)};oldpack={};drows={r['tag']:r for r in read(R/'DIAG1266.json')['rows']}
 for c in read(R/'DIAG_INPUTS1266.json')['cases']:
  ref=c['reference'];tag=ref['tag']
  if tag not in oldpack:oldpack[tag]=with_corpus(oldcp,lambda:plant(ref['language'],ref['seed'],26,600,'T','pilot'))
  p,ans=oldpack[tag];assert sha(serial(p))==ref['input']['sha256'];n=83
  if c['way']=='random':order=list(range(n));random.Random(1266000000100+oldindex[tag]).shuffle(order)
  else:order=sorted(range(n),key=lambda y:(min((t for rr in p['ciphertext'] for t,v in enumerate(rr) if v==y),default=10**9),y))
  pp=dict(p,cap=600,fixed_names={str(y):ans['q'][y] for y in order[:c['count']]});restored.append(ensure_packet(pp,drows[c['tag']]['input']))
 # The supplied-name compatibility packet is an old PUBLIC synthetic input.
 row=read(R/'SUPPLIED_NAMES1266.json');source=ROOT/row['source']['path']
 if source.exists() and '--rebuild-supplied' not in sys.argv:assert pin(source)==row['source'];p=read(source)
 else:
  c=next(c for c in read(ROOT/'results/tcround_1256_20261110/INPUTS_pilot26.json')['cases'] if c['tag']=='pilot26_plant1_FI');oldcp=corpus_for('results/tcround_1256_20261110/SOURCES1256.json')
  def make_old():
   pp,aa=model.plant(c['language'],c['seed'],kind='S3');pp.update(crib=aa['plaintext'],fixed_actions={str(j):r for j,r in enumerate(aa['T']) if j not in set(ORDER[:26])},cap=600,engine='matrix',fold_words=True,fixed_q=aa['q']);return pp
  p=with_corpus(oldcp,make_old)
 restored.append(ensure_packet(p,row['row']['input']))
 write(G/'replay/INPUT_REGEN1266.json',dict(utc=utc(),status='PASS',inputs=restored,count=len(restored),retained_answer_files_read=False,old_storage_writes=False,public_catalogs=['1266','1260','1256 if needed']));print('INPUT REGEN PASS',len(restored),flush=True)
if __name__=='__main__':main()
