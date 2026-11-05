"""Replay frozen source seeds, never choose replacement books or outcomes."""
from cd1089_sources import *

def main():
 clock('stage5_source_replay_before');books={};rows=[]
 for p in sorted(R.glob('SOURCE_*1089.json')):
  for b in read(p)['books']:
   books[b['book']]=b
   for key in ['raw','normalized']:
    path=ROOT/b[key]['path']
    if not path.exists():
     got=fetch(b['book']);assert got[key]['sha256']==b[key]['sha256']
    assert sha(path)==b[key]['sha256']
 # Exact own development and ladder-answer paths only.
 inputs=[(p,read(p))for p in sorted((G/'development').glob('*.json'))if not any(s in p.name for s in ['_null','_wrong'])]
 for seal in sorted(R.glob('*_INPUT_SEAL1089.json')):
  for c in read(seal)['cases']:
   if c['source_pass']:inputs.append((ROOT/c['answer']['path'],read(ROOT/c['answer']['path'])))
   else:
    name=read(seal)['recipe'];m=recipe(name);book=books[c['book']]
    try:source_join(m,c['seed'],(ROOT/book['normalized']['path']).read_text(),classes(m,c['seed']))
    except RuntimeError as e:assert str(e)==c['error'];rows.append(dict(seed=c['seed'],recipe=name,frozen_source_failure_exact=True))
    else:raise AssertionError('Frozen source failure did not replay')
 for p,x in inputs:
  name=x['recipe']['name'];m=recipe(name);seed=x['seed'];book=books[x['book']];h=classes(m,seed);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma);pt,prov,copies=source_join(m,seed,(ROOT/book['normalized']['path']).read_text(),h)
  assert pt==x['plaintext']and canon(prov)==canon(x['provenance'])and sigma==x['naming']and h==x['classmap']and encode(m,pt,sigma,h)==x['ciphertext']
  rows.append(dict(seed=seed,recipe=name,book=x['book'],artifact=pin(p),exact=True))
 write(R/'SEED_REPLAY1089.json',dict(status='PASS',rows=rows,replayed=len(rows),no_new_freshness_draw=True,regeneration='Fetch exactly SOURCE_*1089 public book IDs if missing, verify pinned raw/normalized hashes, regenerate frozen1089seeds. Solver inputs can be recreated from these answers and SHAPES; exact original capped CP execution streams and timing are archived by manifest, not claimed deterministic at another wall-clock schedule.'))
 clock('stage5_source_replay_complete',cases=len(rows))
if __name__=='__main__':main()
