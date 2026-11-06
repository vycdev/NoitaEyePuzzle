"""Regenerate synthetic1117packets in a new owned ignored directory, no Git.

This never imports an Eye packet, runs an Eye census or selects Eye plaintext.
Frozen source/answer/receipt files are read-only. It needs the pinned language
assets recorded in GENERATED_MANIFEST1117 (or their exact1076paths in a lane).
"""
from m91w1117_sources import *
import argparse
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
  if not src.exists():src=locate(rel)
  assert sha(src)==TABLE_SHA;shutil.copyfile(src,out/name)
 if not args.packets_only:
  build();subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m91w1117_census.cpp'),'-o',str(out/'census')],check=True)
 else:
  for name in ['independent.dylib','frozen751.dylib']:shutil.copyfile(originalG/name,out/name)
 rows=[]
 for row in pilot['cases']:
  b=next(b for b in books if b['book']==row['book']);source=ROOT/b['normalized']['path']
  if source.exists():assert sha(source)==b['normalized']['sha256'];corpus=source.read_text()
  else:
   fetched=fetch(b['book']);assert fetched['normalized']['sha256']==b['normalized']['sha256'];corpus=(ROOT/fetched['normalized']['path']).read_text()
  q=random.Random(row['seed']).randrange(83);sig=list(range(83));random.Random(row['seed']+3000).shuffle(sig);pt,prov,copies=source_join(row['model'],q,row['seed'],corpus);ct=physical_literal(row['model'],q,pt,sig)
  assert ct==read(ROOT/row['plant']['path'])['ciphertext']
  child,cert=strict_null(ct,row['nullseed']);assert child==read(ROOT/row['null']['path'])['ciphertext'] and json.loads(json.dumps(cert))==read(ROOT/row['null_certificate']['path'])
  write(out/f'inputs/{row["model"]}_{row["i"]}.json',dict(ciphertext=ct,null=child,seed=row['seed'],nullseed=row['nullseed']))
  if not args.packets_only:
   expected=next(r for r in power['rows'] if r['model']==row['model'] and r['i']==row['i'])
   for kind,data,keys in [('plant',ct,expected['plant_keys']),('null',child,expected['null_keys'])]:
    o,c=solve(row['model'],data,f'{row["model"]}_{kind}{row["i"]}',cap=30,score=True);assert o['status']=='COMPLETE' and o['accepted_keys']==keys
   assert sum(a==b for a,b in zip(sum(pt,[]),sum(read(out/f'outputs/{row["model"]}_plant{row["i"]}.json')['selected']['text'],[])))==expected['correct']
  rows.append(dict(model=row['model'],case=row['i'],source_key_null_replay=True))
 for row in controls['rows']:
  x=read(ROOT/row['reduced']['artifact']['path']);rng=random.Random(x['seed']);pt=[[rng.randrange(2) for _ in range(k)] for k in [11,12,13]];q=rng.randrange(5);sig=list(range(5));rng.shuffle(sig);ct=physical_literal(row['model'],q,pt,sig,5,2,3);assert ct==x['ciphertext']
  if not args.packets_only:
   o,c=solve(row['model'],ct,f'reduced_{row["model"]}',n=5,A=2,switch=3,cap=30);assert o['status']=='COMPLETE' and o['accepted_keys']==row['reduced']['keys']
  x=read(ROOT/row['full']['artifact']['path']);rng=random.Random(x['seed']);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L];ct=physical_literal(row['model'],q,pt,sig);assert ct==x['ciphertext']
  if not args.packets_only:
   o,c=solve(row['model'],ct,f'full_{row["model"]}',cap=30);assert o['status']=='COMPLETE' and o['accepted_keys']==row['full']['native']['accepted_keys']
 write(out/'REGENERATION.json',dict(status='PASS',packets_only=args.packets_only,rows=rows,uniform_controls=len(controls['rows']),Eye_access=False,output=str(out.relative_to(ROOT))));print(str(out),flush=True)
if __name__=='__main__':main()
