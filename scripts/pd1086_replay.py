from pd1086_source import *
def main():
 clock('stage5_seed_replay_before');rows=[]
 for base in MENU:
  for k in range(4):
   p=G/f'development/{base["name"]}{k}.json'
   if not p.exists():continue
   saved=read(p);m=saved['recipe'];seed=saved['seed'];book=next(b for b in read(R/'development_SOURCE1086.json')['books']if b['book']==saved['book']);h=classes(m,seed);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma);pt,prov,copies=source_join(m,seed,(ROOT/book['normalized']['path']).read_text(),h);ct=encode(m,pt,sigma,h);assert pt==saved['plaintext']and canon(prov)==canon(saved['provenance'])and h==saved['classmap']and sigma==saved['naming']and ct==saved['ciphertext'];rows.append(dict(seed=seed,recipe=m['name'],book=saved['book'],artifact=pin(p),exact=True))
 # Replay every successful fresh cohort draw after its sealed grading phase.
 for seal in sorted([*R.glob('*_INPUT_SEAL1086.json'),*(R/'raw_bank1').glob('*_INPUT_SEAL1086.json')]):
  x=read(seal)
  if 'recipe'not in x or 'phase'not in x:continue
  name=x['recipe'];m=recipe(name);source=read(ROOT/x['source_manifest']['path'])['books']if'source_manifest'in x else read(R/f'{name}_{x["phase"]}_SOURCE1086.json')['books']
  for c in x['cases']:
   if 'plant'not in c:continue
   seed=c['seed'];b=next(b for b in source if b['book']==c['book']);h=classes(m,seed);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma);pt,prov,copies=source_join(m,seed,(ROOT/b['normalized']['path']).read_text(),h);ans=read(ROOT/c['answer']['path']);assert pt==ans['plaintext']and canon(prov)==canon(ans['source'])and h==ans['classmap']and sigma==ans['naming'];assert encode(m,pt,sigma,h)==read(ROOT/c['plant']['path'])['ciphertext'];rows.append(dict(recipe=name,seed=seed,book=c['book'],exact=True))
 write(R/'SEED_REPLAY1086.json',dict(status='PASS',cases=len(rows),rows=rows,source_failure_cases='Retained in PROPOSALS1086; successful generated cases replay exactly, no source redraw.'));clock('stage5_seed_replay_complete',cases=len(rows))
if __name__=='__main__':main()
