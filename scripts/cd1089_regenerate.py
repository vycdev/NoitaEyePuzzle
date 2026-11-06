"""Replay frozen source seeds, never choose replacement books or outcomes."""
from cd1089_sources import *
if '--offline'in sys.argv:
 def clock(stage,**kw):
  print(canon(dict(stage=stage,offline_replay=True,**kw)),flush=True);return 0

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
 # Rebuild only exact task-owned development paths named by their freeze.
 inputs=[];devbooks=read(R/'SOURCE_development1089.json')['books']
 for c in read(R/'REFUTATION_FREEZE1089.json')['cases']:
  if 'error'in c:continue
  p=ROOT/c['plant']['path'];seed=1089010000+ADMITTED.index(c['recipe'])*100+c['i']
  if not p.exists():plant(c['recipe'],seed,devbooks[c['i']],p)
  assert sha(p)==c['plant']['sha256'];x=read(p);inputs.append((p,x))
  np_=ROOT/c['null']['path'];wp=ROOT/c['wrong']['path']
  if not np_.exists():
   if not(G/'independent.dylib').exists():build_detectors()
   child,cert=make_null(x['recipe'],x['ciphertext'],seed+1000,truth=None);write(np_,dict(ciphertext=child))
  if not wp.exists():write(wp,[wrong_crib(x['plaintext'],SHAPES[0],1089015000+ADMITTED.index(c['recipe'])*10000+100*c['i']+j)for j in range(20)])
  assert sha(np_)==c['null']['sha256']and sha(wp)==c['wrong']['sha256']
 for seal in sorted(R.glob('*_INPUT_SEAL1089.json')):
  if 'phase'not in read(seal):continue
  for c in read(seal)['cases']:
   if c['source_pass']:
    sp=read(seal);ap=ROOT/c['answer']['path'];m=recipe(sp['recipe']);book=books[c['book']]
    if not ap.exists():plant(sp['recipe'],c['seed'],book,ap)
    assert sha(ap)==c['answer']['sha256'];answer=read(ap);ip=ROOT/c['input']['path']
    if not ip.exists():write(ip,dict(ciphertext=answer['ciphertext'],crib=crib_of(answer['plaintext'],sp['shape']),recipe=m))
    assert sha(ip)==c['input']['sha256']
    for q in c.get('nulls',[]):
     np_=ROOT/q['input']['path']
     if not np_.exists():
      if not(G/'independent.dylib').exists():build_detectors()
      child,cert=make_null(m,answer['ciphertext'],c['seed']+5000+(q['kind']=='true')*10000,truth=None);known=crib_of(answer['plaintext'],sp['shape'])if q['kind']=='true'else wrong_crib(answer['plaintext'],sp['shape'],c['seed']+7000);write(np_,dict(ciphertext=child,crib=known,recipe=m))
     assert sha(np_)==q['input']['sha256']
    inputs.append((ap,answer))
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
