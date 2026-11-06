"""Reconstruct frozen synthetic1120science in a fresh owned ignored directory.

Never imports Eye data, mutates Git, writes a frozen receipt, or touches another
clone. Existing public language/source copies are preferred; missing public
prose is fetched by its frozen URL/hash. No new sources or seeds are selected.
"""
from m92_1120_sources import *
import argparse
def digest(x):return hashlib.sha256((json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--packets-only',action='store_true');ap.add_argument('--limit',type=int);args=ap.parse_args();originalG=G;originalR=R
 pilot=read(originalR/'PILOT1120.json');power=read(originalR/'POWER1120.json');controls=read(originalR/'CONTROLS1120.json');books=read(originalR/'PILOT_SOURCES1120.json')['books']
 out=originalG/('replay_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));out.mkdir(parents=True,exist_ok=False)
 for name in ['inputs','answers','outputs','books','tmp','cache','receipts']:(out/name).mkdir()
 for name,mod in list(sys.modules.items()):
  if name.startswith('m92_1120_'):
   if hasattr(mod,'G'):mod.G=out
   if hasattr(mod,'R'):mod.R=out/'receipts'
 for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(out/'tmp')
 os.environ['XDG_CACHE_HOME']=str(out/'cache');os.environ['CLANG_MODULE_CACHE_PATH']=str(out/'cache/clang')
 if not args.packets_only:
  src=originalG/'selector27.bin'
  if not src.exists():src=locate('generated/fs1076/selector27.bin')
  assert sha(src)==TABLE_SHA;shutil.copyfile(src,out/'selector27.bin')
  subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m92_1120_census.cpp'),'-o',str(out/'census')],check=True)
 for name in ['independent.dylib','frozen751.dylib']:
  if (originalG/name).exists():shutil.copyfile(originalG/name,out/name)
  else:build();break
 rows=[]
 for r in pilot['cases'][:args.limit]:
  b=next(x for x in books if x['book']==r['book']);source=ROOT/b['normalized']['path']
  if source.exists():assert sha(source)==b['normalized']['sha256'];corpus=source.read_text()
  else:
   fresh=fetch(b['book']);assert fresh['normalized']['sha256']==b['normalized']['sha256'];corpus=(ROOT/fresh['normalized']['path']).read_text()
  q=random.Random(r['seed']).randrange(83);sig=list(range(83));random.Random(r['seed']+3000).shuffle(sig);pt,prov,copies=source_join(r['model'],q,r['seed'],corpus);ct=physical_literal(r['model'],q,pt,sig)
  assert digest(dict(ciphertext=ct))==r['plant']['sha256'];assert digest(dict(model=r['model'],seed=r['seed'],q=q,naming=sig,plaintext=pt,provenance=prov,book=r['book']))==r['answer']['sha256']
  try:child,cert=strict_null(ct,r['nullseed'])
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=r['nullseed'],error=str(e),no_redraw=True)
  assert digest(dict(ciphertext=child,status=cert.get('status','CERTIFIED')))==r['null']['sha256'];assert json.loads(json.dumps(cert))==read(ROOT/r['null_certificate']['path'])
  write(out/f'inputs/{r["model"]}_{r["i"]}.json',dict(ciphertext=ct,null=child,seed=r['seed'],nullseed=r['nullseed']))
  if not args.packets_only:
   expected=next(x for x in power['rows'] if x['model']==r['model'] and x['case']==r['i'])
   for kind,data,keys in [('plant',ct,expected['plant_keys']),('null',child,expected['null_keys'])]:
    if data is None:continue
    o,c=solve(r['model'],data,f'{r["model"]}_{kind}{r["i"]}',cap=30,score=True);assert o['status']=='COMPLETE' and o['accepted_keys']==keys
    if kind=='plant':assert sum(a==b for a,b in zip(sum(pt,[]),sum(o['selected']['text'],[])))==expected['correct']
  rows.append(dict(model=r['model'],case=r['i'],source_key_null_replay=True))
 for r in controls['rows']:
  for kind,n,A,sw in [('reduced',5,2,3),('full',83,27,49)]:
   x=read(ROOT/r[kind]['artifact']['path']);rng=random.Random(x['seed']);q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A) for _ in range(k)] for k in ([11,12,13] if n==5 else L)];ct=physical_literal(r['model'],q,pt,sig,n,A,sw)
   assert q==x['q'] and sig==x['naming'] and pt==x['plaintext'] and ct==x['ciphertext'];write(out/f'inputs/{kind}_{r["model"]}.json',dict(ciphertext=ct,q=q,naming=sig,plaintext=pt))
   if kind=='reduced' and not args.packets_only:
    o,c=solve(r['model'],ct,f'reduced_{r["model"]}',n=n,A=A,switch=sw,cap=30);assert o['status']=='COMPLETE' and o['accepted_keys']==r['reduced']['keys']
 write(out/'REGENERATION.json',dict(status='PASS',packets_only=args.packets_only,rows=rows,uniform_controls=len(controls['rows']),Eye_access=False,output=str(out.relative_to(ROOT))));print(str(out),flush=True)
if __name__=='__main__':main()
