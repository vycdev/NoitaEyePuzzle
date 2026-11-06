"""Regenerate frozen synthetic pilot packets without touching prior bulk."""
from ot1096_sources import *

def main():
 clock('regeneration_before')
 # Reuse the frozen reservations; never re-audit or change books on replay.
 books=read(R/'RESERVATIONS1096.json')['four_fresh_books']
 for b in books:
  out=fetch(b['book'])
  assert all(out[k]['sha256']==b[k]['sha256']for k in ['raw','normalized'])
 prior=read(ROOT/'results/cribdeck_1089_20261106/SOURCE_development1089.json')['books'];f=read(R/'PILOT_INPUT_SEAL1096.json');rows=[]
 build_detectors()
 for i in range(2):
  b=prior[i];out=fetch(b['book']);assert out['normalized']['sha256']==b['normalized']['sha256']
  m=recipe('PORT10');seed=1089010200+i;h=classes(m,seed);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma)
  pt,prov,copies=source_join(m,seed,(ROOT/out['normalized']['path']).read_text(),h);ct=encode(m,pt,sigma,h)
  write(G/f'answers/regenerated_pilot{i}.json',dict(recipe=m,seed=seed,book=b['book'],ciphertext=ct,plaintext=pt,naming=sigma,classmap=h,provenance=prov,copies=copies))
  child,cert=make_null(m,ct,seed+1000,truth=None)
  for kind,packet in [('plant',ct),('null',child)]:
   frozen=next(z for z in f['cases']if z['case']==i and z['kind']==kind)
   p=G/f'regenerated/pilot{i}_{kind}.json';write(p,dict(recipe=m,ciphertext=packet));assert sha(p)==frozen['input']['sha256']
   target=ROOT/frozen['input']['path']
   if target.exists():assert sha(target)==sha(p)
   else:target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
   rows.append(dict(case=i,kind=kind,packet=pin(p),byte_exact=True))
 write(R/'PACKET_REPLAY1096.json',dict(status='PASS',rows=rows,old_generated_paths_written=False))
 clock('regeneration_complete',packets=len(rows))
if __name__=='__main__':main()
