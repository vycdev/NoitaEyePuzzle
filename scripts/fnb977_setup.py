from fnb977_common import *
import urllib.request
def pins():
 checkpoint('stage0_before')
 paths=[OLD/'ENGINE_SPEC.md',OLD/'PILOT_FREEZE.json',OLD/'CELL_TABLE.json']
 paths+=sorted((ROOT/'scripts').glob('fnc972_*'))
 paths+=sorted((OG/'inputs').glob('*.json'))+sorted((OG/'answers').glob('*.json'))+sorted((OG/'outputs').glob('*.json'))
 write(R/'PINS.json',{'files':{str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size)for p in paths if p.is_file()},'policy':'972 inputs/answers/witnesses and source pinned read-only. No 973/976 ignored output, Eye packet or private fixture access.'})
 write(R/'START.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),awake_cap=14400,new_search_cutoff=11700,machine_cap=12000,workers=1,owned=['scripts/fnb977_*','results/fn_beam_977_20261103/','notes/FREE_NAMING_BEAM_20261103.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html']))
 write(R/'FOLD_START.json',fold());checkpoint('stage0_checkpoint')
def sources():
 checkpoint('stage1_models_before');t=time.monotonic()
 # Filename-only discovery of tracked top-level registries; exact reads below.
 files=subprocess.check_output(['git','ls-files','results'],text=True).splitlines()
 paths=[p for p in files if len(Path(p).parts)==3 and p.endswith('.json') and any(k in Path(p).name.upper()for k in ['SOURCE','FREEZE']) and (re.search(r'(?:_|/)(?:95[89]|96\d|97[0-6])_',p)or p.startswith(('results/marathon64_20261103/','results/marathon66_20261103/')))]
 ids={10927,13850,13919,11296};hashes=set();regs=[]
 def walk(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if k.lower()in ['book','book_id','bid','pg_id','ebook']and isinstance(v,(int,str))and str(v).isdigit():ids.add(int(v))
    if k.lower()in ['chosen','books','source','sources','book_ids','pilot','gate','a27','a30','en','fi','english','finnish','excluded_book_ids']:
     def nums(v):
      if isinstance(v,int)and 10<=v<=100000:ids.add(v)
      elif isinstance(v,list):
       for a in v:nums(a)
      elif isinstance(v,dict):
       for a in v.values():nums(a)
     nums(v)
    walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
  elif isinstance(x,str):
   hashes.update(re.findall(r'\b[0-9a-f]{64}\b',x));ids.update(map(int,re.findall(r'(?:PG|(?:epub|ebooks)/|pg)(\d{2,5})',x,re.I)))
 for p in paths:
  walk(read(ROOT/p));regs.append(dict(path=p,sha256=sha(ROOT/p)))
 choices={27:[2956,4300],30:[13745,11967]}
 assert not ids.intersection(sum(choices.values(),[])),('BOOK_OVERLAP',ids.intersection(sum(choices.values(),[])))
 write(R/'SOURCE_FREEZE.json',dict(training=choices,excluded_ids=sorted(ids),registries=regs,excluded_hashes=sorted(hashes),normalization='Gutenberg body only; lower-case; exact alphabet retention, same as972; additionally compare whitespace-collapsed normalized hashes.',selection='Two public English prose books and two Finnish books, selected by language and availability before decoding; excluded H books and every published958-976 source/freeze registry. 976 reuses972; no976 ignored output consulted.'))
 import numpy as np
 models=[];books=[]
 for A,bids in choices.items():
  counts=[None]+[np.zeros(A**n,dtype=np.float64)for n in range(1,5)]
  for bid in bids:
   url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'books/pg{bid}.txt'
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=45).read())
   raw=p.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.*)',raw,re.M)[1]
   assert ('English'if A==27 else'Finnish')in lang,(bid,lang)
   a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
   body=raw[a.end():z.start()];text=''.join(c for c in body.lower()if c in ALPH[A]);norm=G/f'books/A{A}_{bid}.txt';norm.write_text(text)
   collapsed=' '.join(''.join(c if c in ALPH[A]else' 'for c in body.lower()).split())
   variants={sha(norm),hashlib.sha256(collapsed.encode()).hexdigest()};assert not variants.intersection(hashes),('NORMALIZED_OVERLAP',bid)
   v=np.fromiter((ALPH[A].index(c)for c in text),dtype=np.int64);assert len(v)>10000
   for n in range(1,5):
    code=np.zeros(len(v)-n+1,dtype=np.int64)
    for j in range(n):code=code*A+v[j:j+len(code)]
    counts[n]+=np.bincount(code,minlength=A**n)
   books.append(dict(book=bid,A=A,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1],raw_sha256=sha(p),normalized_sha256=sha(norm),comparison_hashes=sorted(variants),characters=len(text),language=lang,excluded_id_overlap=False,excluded_hash_overlap=False))
  # Interpolated order4: hierarchical Dirichlet interpolation, alpha total=10.
  unigram=(counts[1]+0.1)/(counts[1].sum()+A*0.1);probs=[None,unigram]
  for n in range(2,5):
   mat=counts[n].reshape(-1,A);back=np.tile(probs[n-1].reshape(-1,A),(A,1));probs.append(((mat+10*back)/(mat.sum(axis=1)[:,None]+10)).ravel())
  values=np.concatenate([np.log(probs[n]).astype('<f4')for n in range(1,5)]);path=G/f'models/A{A}.bin';values.tofile(path)
  # Every context probability sums to1; no -inf/hard floor.
  assert all(np.allclose(probs[n].reshape(-1,A).sum(axis=1),1)for n in range(1,5))
  models.append(dict(A=A,path=str(path.relative_to(ROOT)),sha256=sha(path),order=4,smoothing='unigram add0.1; higher orders interpolated Dirichlet total10 against lower-order suffix',bytes=path.stat().st_size,min_logp=float(values.min()),normalization_pass=True))
 write(R/'MODELS.json',dict(books=books,models=models,freeze_before_decode=True,leak_check=dict(registry_count=len(regs),ids_disjoint=True,normalized_hashes_disjoint=True,H_books_excluded=[10927,13850,13919,11296]),source_freeze_sha256=sha(R/'SOURCE_FREEZE.json')))
 charge('model_setup',time.monotonic()-t);checkpoint('stage1_models_checkpoint')
if __name__=='__main__':
 if sys.argv[1]=='pins':pins()
 else:sources()
