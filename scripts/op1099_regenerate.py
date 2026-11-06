"""Regenerate only frozen synthetic packets; never read the Eye parent."""
from op1099_sources import *
from op1099_recount import physical
if '--offline'in sys.argv:
 def clock(stage,**kw):print(canon(dict(stage=stage,offline_replay=True,**kw)),flush=True)

def main():
 clock('regenerate_synthetic_before');build_detectors();truth_characters=0;used_books=[];oldbooks=read(ROOT/'results/cribdeck_1089_20261106/SOURCE_development1089.json')['books'];frozen=read(R/'PILOT_INPUT_SEAL1099.json');rows=[]
 for i in range(2):
  book=oldbooks[i];prior=ROOT/book['normalized']['path'];dest=G/f'books/A27_{book["book"]}.txt'
  if not dest.exists():
   if prior.exists():assert sha(prior)==book['normalized']['sha256'];dest.write_bytes(prior.read_bytes())
   else:fetch(book['book'])
  assert sha(dest)==book['normalized']['sha256'];used_books.append(dict(book=book['book'],role='exposed_replay_not_fresh_gate',normalized=pin(dest),original_source=book['normalized']))
  seed=1089010200+i;m=recipe('PORT10');h=classes(m,seed);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma);pt,prov,copies=source_join(m,seed,dest.read_text(),h);ct=encode(m,pt,sigma,h)
  answer=dict(recipe=m,seed=seed,book=book['book'],ciphertext=ct,plaintext=pt,naming=sigma,classmap=h,provenance=prov,copies=copies);ap=G/f'answers/pilot{i}.json'
  if ap.exists():assert canon(read(ap))==canon(answer)
  write(ap,answer);truth_characters+=physical(dict(text=pt,naming=sigma,classmap=h),83,27,2,0,m['bank'],h,m['actions'],ct,None,None);child,cert=make_null(m,ct,seed+1000,truth=None)
  for kind,packet in [('plant',ct),('null',child)]:
   p=G/f'inputs/pilot{i}_{kind}.json';write(p,dict(recipe=m,ciphertext=packet));expected=next(z for z in frozen['cases']if z['case']==i and z['kind']==kind);assert sha(p)==expected['input']['sha256'];rows.append(dict(case=i,kind=kind,packet=pin(p),exact=True))
 for b in read(R/'RESERVATIONS1099.json')['four_fresh_books']:
  p=ROOT/b['normalized']['path']
  if not p.exists():fetch(b['book'])
  assert sha(p)==b['normalized']['sha256']
 write(R/'SOURCES1099.json',dict(used_ids=[b['book']for b in used_books],books=used_books,fresh_gate_plants_generated=0,transferred_gate_books_untouched=True))
 write(R/'SEED_REPLAY1099.json',dict(status='PASS',rows=rows,known_plant_characters_independently_reencrypted=truth_characters,plants=2,strict_nulls=2,source_provenance_and_full_answer_equal=True,fresh_gate_plants_generated=0))
 write(R/'INPUT_REGENERATION1099.json',dict(status='PASS',packets=rows,public_sources_only=True,fresh_gate_plants_generated=0,Eye_unopened=True,no_old_generated_writes=True));clock('regenerate_synthetic_complete',packets=4)
if __name__=='__main__':main()
