"""Rebuild synthetic scientific inputs from frozen public-source metadata.
Never rerun freshness selection, overwrite a historical input, or open Eye sources.
"""
from pd1086_source import *

def main():
 clock('stage5_regenerate_before');dest=G/'rebuild';dest.mkdir(parents=True,exist_ok=True);corpora={};books={};rows=[]
 for source in sorted(R.glob('*_SOURCE1086.json')):
  for b in read(source)['books']:books[b['book']]=b
 for bid,b in books.items():
  original=ROOT/b['raw']['path'];target=dest/f'books/PG{bid}.raw.txt';target.parent.mkdir(parents=True,exist_ok=True)
  if original.exists():target.write_bytes(original.read_bytes())
  else:
   with urllib.request.urlopen(b['url'],timeout=30)as response:target.write_bytes(response.read())
  assert sha(target)==b['raw']['sha256'],('Public source bytes changed',bid)
  raw=target.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
  body=unicodedata.normalize('NFKD',raw[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip();np_=dest/f'books/A27_{bid}.txt';np_.write_text(norm);assert sha(np_)==b['normalized']['sha256'];corpora[bid]=norm
 import pd1086_source as source_module
 source_module.G=dest;source_module.build_detectors();props=read(R/'PROPOSALS1086.json')
 for r in props['rows']:
  m=recipe(r['recipe'])
  for k,c in enumerate(r['cases']):
   seed=c['seed'];h=classes(m,seed);sig=list(range(83));random.Random(seed+3000).shuffle(sig)
   try:pt,prov,copies=source_join(m,seed,corpora[c['book']],h)
   except RuntimeError as e:assert c.get('error')==str(e);rows.append(dict(recipe=m['name'],seed=seed,source_failure_replayed=True));continue
   ct=encode(m,pt,sig,h);ms,hits=source_module.measures(ct,copies);p=dest/f'development/{m["name"]}{k}.json';write(p,dict(recipe=m,seed=seed,book=c['book'],classmap=h,naming=sig,plaintext=pt,provenance=prov,copies=copies,ciphertext=ct,hits=hits));assert sha(p)==c['artifact']['sha256'];rows.append(dict(recipe=m['name'],seed=seed,artifact=pin(p),exact=True))
 for seal in sorted([*R.glob('*_INPUT_SEAL1086.json'),*(R/'raw_bank1').glob('*_INPUT_SEAL1086.json')]):
  x=read(seal)
  if 'recipe'not in x or 'phase'not in x:continue
  name=x['recipe'];phase=x['phase'];m=recipe(name)
  for c in x['cases']:
   if 'plant'not in c:continue
   seed=c['seed'];h=classes(m,seed);sig=list(range(83));random.Random(seed+3000).shuffle(sig);pt,prov,copies=source_join(m,seed,corpora[c['book']],h);ct=encode(m,pt,sig,h);child,cert=source_module.make_null(m,ct,seed+1000,truth=None if m['rule']=='unknown'else pt)
   for key,data in [('plant',dict(ciphertext=ct)),('null',dict(ciphertext=child)),('answer',dict(plaintext=pt,naming=sig,classmap=h,source=prov,seed=seed,book=c['book']))]:
    p=dest/f'{x.get("arm","")}{name}_{phase}/{key}{c["i"]}.json';write(p,data);assert sha(p)==c[key]['sha256'];rows.append(dict(recipe=name,phase=phase,seed=seed,kind=key,artifact=pin(p),exact=True))
 write(G/'REBUILD_CHECK1086.json',dict(status='PASS',rows=rows,books=len(books),actual_input_access=False,scope='All successfuldevelopmentartifactsandfrozenrecoverysyntheticplant/null/answersrebuiltbyteexactly;failedsourcebridgesreplaythefrozenerror. No old output,census,gate or Eye call rerun.'));clock('stage5_regenerate_complete',artifacts=len(rows),books=len(books))
if __name__=='__main__':main()
