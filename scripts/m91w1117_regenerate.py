"""Regenerate synthetic1117packets in a new owned ignored directory, no Git.

This never imports an Eye packet, runs an Eye census or selects Eye plaintext.
Frozen source/answer/receipt files are read-only. It needs the pinned language
assets recorded in GENERATED_MANIFEST1117 (or their exact1076paths in a lane).
"""
from m91w1117_sources import *
import argparse
def json_sha(x):return hashlib.sha256((json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()).hexdigest()
def rebuild_selector(out):
 """Exact1076normalization/interpolation, only if every pinned copy is absent."""
 meta=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json');seqs=[]
 for b in meta['books']:
  bid=b['book'];rawp=out/f'books/SELECTOR_PG{bid}.raw.txt'
  rawp.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=25).read());raw=rawp.read_text(encoding='utf-8-sig')
  start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
  norm=''.join(c for c in unicodedata.normalize('NFKD',raw[start.end():end.start()].lower()) if not unicodedata.combining(c));norm=' '.join(re.sub('[^a-z]+',' ',norm).split());assert hashlib.sha256(norm.encode()).hexdigest()==b['normalized']['sha256']
  (out/f'books/SELECTOR_A27_{bid}.txt').write_text(norm);seqs.append(np.fromiter((ABC.index(c) for c in norm[:250000]),np.int32))
 prob=None
 with (out/'selector27.bin').open('wb') as f:
  for n in range(1,6):
   cnt=np.zeros(27**n,np.int64)
   for seq in seqs:
    ix=np.zeros(len(seq)-n+1,np.int32)
    for j in range(n):ix=ix*27+seq[j:j+len(ix)]
    cnt+=np.bincount(ix,minlength=27**n)
   cnt=cnt.reshape((27,)*n);prob=(cnt+.1)/(cnt.sum()+.1*27) if n==1 else (cnt+10*np.expand_dims(prob,0))/(cnt.sum(axis=-1,keepdims=True)+10)
   np.ascontiguousarray(np.log(prob).ravel(),dtype='<f8').tofile(f)
 assert sha(out/'selector27.bin')==TABLE_SHA
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--synthetic',action='store_true',required=True);ap.add_argument('--packets-only',action='store_true');args=ap.parse_args()
 originalG=G;originalR=R;pilot=read(originalR/'PILOT1117.json');power=read(originalR/'POWER1117.json');controls=read(originalR/'CONTROLS1117.json');books=read(originalR/'PILOT_SOURCES1117.json')['books']
 out=originalG/('replay_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));out.mkdir(parents=True,exist_ok=False)
 for name in ['inputs','answers','outputs','books','tmp','cache','receipts']: (out/name).mkdir()
 # All copied functions bind module globals; redirect every owned module.
 for name,mod in list(sys.modules.items()):
  if name.startswith('m91w1117_'):
   if hasattr(mod,'G'):mod.G=out
   if hasattr(mod,'R'):mod.R=out/'receipts'
 for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(out/'tmp')
 os.environ['XDG_CACHE_HOME']=str(out/'cache');os.environ['CLANG_MODULE_CACHE_PATH']=str(out/'cache/clang')
 # These exact paths are administrative references, never searched by filename.
 for name,rel in ([] if args.packets_only else [('selector27.bin','generated/fs1076/selector27.bin')]):
  src=originalG/name
  if not src.exists():
   try:src=locate(rel)
   except FileNotFoundError:rebuild_selector(out);continue
  assert sha(src)==TABLE_SHA;shutil.copyfile(src,out/name)
 if not args.packets_only:
  build();subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m91w1117_census.cpp'),'-o',str(out/'census')],check=True)
 else:
  if all((originalG/name).exists() for name in ['independent.dylib','frozen751.dylib']):
   for name in ['independent.dylib','frozen751.dylib']:shutil.copyfile(originalG/name,out/name)
  else:build()
 rows=[]
 for row in pilot['cases']:
  b=next(b for b in books if b['book']==row['book']);source=ROOT/b['normalized']['path']
  if source.exists():assert sha(source)==b['normalized']['sha256'];corpus=source.read_text()
  else:
   fetched=fetch(b['book']);assert fetched['normalized']['sha256']==b['normalized']['sha256'];corpus=(ROOT/fetched['normalized']['path']).read_text()
  q=random.Random(row['seed']).randrange(83);sig=list(range(83));random.Random(row['seed']+3000).shuffle(sig);pt,prov,copies=source_join(row['model'],q,row['seed'],corpus);ct=physical_literal(row['model'],q,pt,sig)
  assert json_sha(dict(ciphertext=ct))==row['plant']['sha256']
  assert json_sha(dict(model=row['model'],seed=row['seed'],book=row['book'],q=q,naming=sig,plaintext=pt,provenance=prov))==row['answer']['sha256']
  child,cert=strict_null(ct,row['nullseed']);assert json_sha(dict(ciphertext=child,status=cert.get('status','CERTIFIED')))==row['null']['sha256'] and json.loads(json.dumps(cert))==read(ROOT/row['null_certificate']['path'])
  write(out/f'inputs/{row["model"]}_{row["i"]}.json',dict(ciphertext=ct,null=child,seed=row['seed'],nullseed=row['nullseed']))
  if not args.packets_only:
   expected=next(r for r in power['rows'] if r['model']==row['model'] and r['i']==row['i'])
   for kind,data,keys in [('plant',ct,expected['plant_keys']),('null',child,expected['null_keys'])]:
    o,c=solve(row['model'],data,f'{row["model"]}_{kind}{row["i"]}',cap=30,score=True);assert o['status']=='COMPLETE' and o['accepted_keys']==keys
   assert sum(a==b for a,b in zip(sum(pt,[]),sum(read(out/f'outputs/{row["model"]}_plant{row["i"]}.json')['selected']['text'],[])))==expected['correct']
  rows.append(dict(model=row['model'],case=row['i'],source_key_null_replay=True))
 for r,row in enumerate(controls['rows']):
  seed=1117100000+100*r;rng=random.Random(seed);pt=[[rng.randrange(2) for _ in range(k)] for k in [11,12,13]];q=rng.randrange(5);sig=list(range(5));rng.shuffle(sig);ct=physical_literal(row['model'],q,pt,sig,5,2,3)
  assert json_sha(dict(model=row['model'],seed=seed,n=5,A=2,switch=3,plaintext=pt,q=q,naming=sig,ciphertext=ct))==row['reduced']['artifact']['sha256']
  if not args.packets_only:
   o,c=solve(row['model'],ct,f'reduced_{row["model"]}',n=5,A=2,switch=3,cap=30);assert o['status']=='COMPLETE' and o['accepted_keys']==row['reduced']['keys']
  seed=1117110000+100*r;rng=random.Random(seed);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L];ct=physical_literal(row['model'],q,pt,sig)
  assert json_sha(dict(model=row['model'],seed=seed,q=q,naming=sig,plaintext=pt,ciphertext=ct))==row['full']['artifact']['sha256']
  if not args.packets_only:
   o,c=solve(row['model'],ct,f'full_{row["model"]}',cap=30);assert o['status']=='COMPLETE' and o['accepted_keys']==row['full']['native']['accepted_keys']
 write(out/'REGENERATION.json',dict(status='PASS',packets_only=args.packets_only,rows=rows,uniform_controls=len(controls['rows']),Eye_access=False,output=str(out.relative_to(ROOT))));print(str(out),flush=True)
if __name__=='__main__':main()
