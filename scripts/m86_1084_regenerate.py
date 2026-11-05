"""Rebuild deterministic synthetic inputs from committed seals and public books.

Solver outputs/log clocks are obtained by rerunning the frozen calls; execution
times need not repeat. This helper never reads or runs an Eye input.
"""
from m86_1084_common import *
def save_checked(p,obj,expected):
 raw=(json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==expected['sha256'];p=Path(p)
 if p.exists():assert p.read_bytes()==raw
 else:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
def main():
 from m86_1084_sources import fetch
 from m86_1084_source import source_join
 from m86_1084_models import encode
 from m86_1084_nulls import make_null
 for p in sorted(R.glob('*_SOURCE1084.json')):
  for b in read(p)['books']:
   got=fetch(b['book']);assert got['normalized']['sha256']==b['normalized']['sha256']and got['raw']['sha256']==b['raw']['sha256']
 if not(G/'independent.dylib').exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
 rebuilt=0
 for p in sorted(R.glob('*_INPUT_SEAL1084.json')):
  z=read(p)
  if 'cases'not in z:continue
  m=z['model'];books=read(ROOT/z['sources']['path'])['books']
  for e,b in zip(z['cases'],books):
   seed=e['seed'];q=random.Random(seed).randrange(83);pt,prov=source_join(m,q,seed,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(seed+3000).shuffle(sig);ct=encode(m,q,pt,sig);child,cert=make_null(m,ct,seed+1000,truth=pt)
   for role,obj in [('plant',dict(ciphertext=ct)),('answer',dict(key=q,naming=sig,plaintext=pt,book=b['book'],source_provenance=prov)),('null',dict(ciphertext=child)),('certificate',cert)]:save_checked(ROOT/e[role]['path'],obj,e[role]);rebuilt+=1
 if(R/'FILLER_FREEZE1084.json').exists():
  from m86_1084_filler import context,FG
  ns=context()
  for p in sorted(R.glob('FILLER_*_INPUT_SEAL1084.json')):
   z=read(p)
   if 'entries'not in z:continue
   m=z['model'];mi=['RANK7','FOLD11'].index(m);gate=z['phase']=='gate'
   for e in z['entries']:
    shutil.copyfile(G/f'books/A27_{e["book"]}.txt',FG/f'books/A27_{e["book"]}.txt');rng=random.Random(e['key_seed']);key=[rng.randrange(82),rng.randrange(82),rng.randrange(83)]
    for old in e['draws']:
     pt,rank,prov,facts=ns['builder'](m,key,e['book'],old['seed']);assert facts==old['facts']
    sig=list(range(83));random.Random(1084800000+10000*mi+1000*gate+e['i']).shuffle(sig);ct=[[sig[y]for y in r]for r in rank];child,cert=ns['make_null'](ct,1084900000+10000*mi+1000*gate+e['i'])
    for role,obj in [('input',dict(ciphertext=ct)),('answer',dict(key=key,naming=sig,plaintext=pt,source=prov)),('null',dict(ciphertext=child))]:save_checked(ROOT/e[role]['path'],obj,e[role]);rebuilt+=1
 print('Rebuilt/verified deterministic synthetic artifacts',rebuilt)
if __name__=='__main__':main()
