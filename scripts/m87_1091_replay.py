"""Seed replay only; no solver or Eye packet access."""
from m87_1091_source import *
def replay():
 clock('stage4_seed_replay_before');plants=0;checks=0;used=[]
 for p in sorted((G/'plants').glob('development_*.json')):
  z=read(p);source=next(b for b in read(R/'development_SOURCE1091.json')['books'] if b['book']==z['book']);pt,prov,copies=source_join(z['seed'],(ROOT/source['normalized']['path']).read_text());sig=list(range(83));random.Random(1091013000+z['seed']-1091010000).shuffle(sig)
  assert pt==z['plaintext'] and canon(prov)==canon(z['provenance']) and canon(copies)==canon(z['copies']) and sig==z['naming'];assert encode(z['recipe'],pt,sig)==z['ciphertext'];child,nr=loose_block_null(z['ciphertext'],z['null_receipt']['seed']);assert child==z['null'] and nr==z['null_receipt'];plants+=1;checks+=6
 from m87_1091_campaign import make_null
 for p in sorted(R.glob('*_INPUT_SEAL1091.json')):
  if '_EYE_' in p.name:continue
  z=read(p)
  if 'cases' not in z:continue
  name=z['recipe'];phase=z['phase'];m=recipe(name);books=read(R/f'{name}_{phase}_SOURCE1091.json')['books']
  for row in z['cases']:
   ans=read(ROOT/row['answer']['path']);b=next(b for b in books if b['book']==ans['book']);pt,prov,copies=source_join(row['seed'],(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(row['seed']+3000).shuffle(sig);assert pt==ans['plaintext'] and canon(prov)==canon(ans['provenance']) and sig==ans['naming'];ct=encode(m,pt,sig);assert ct==read(ROOT/row['plant']['path'])['ciphertext'];child,cert=make_null(m,ct,row['seed']+1000,truth=pt);assert child==read(ROOT/row['null']['path'])['ciphertext'] and canon(cert)==canon(read(ROOT/row['certificate']['path']));used.append(ans['book']);plants+=1;checks+=6
 pins=read(R/'PINS1091.json');preserved=[]
 for row in pins['files']:
  assert sha(ROOT/row['path'])==row['sha256'],row['path'];preserved.append(row)
 f=read(R/'DECODE_FREEZE1091.json')
 for row in f['files']:assert sha(ROOT/row['path'])==row['sha256'],row['path']
 write(R/'SEED_REPLAY1091.json',dict(status='PASS',plants=plants,artifact_checks=checks,recovery_books=len(used),distinct_recovery_books=len(set(used)),historical_and_frozen_pins_preserved=True,eye_solver_not_rerun=True))
 write(R/'PRESERVATION1091.json',dict(status='PASS',historical=preserved,frozen=f['files'],owner_rule_unchanged=True))
 clock('stage4_seed_replay_complete',plants=plants,checks=checks)
if __name__=='__main__':replay()
