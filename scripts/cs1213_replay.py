"""Literal replay and source/key regeneration for all owned returned puzzle texts."""
from cs1213_clock import *
def main():
 clock('stage5_replay');rows=[];n=0;partial=0
 for p in sorted(R.glob('SEAL_*.json')):
  seal=read(p);assert pin(ROOT/seal['input']['path'])==seal['input'];op=seal.get('output')
  if not op:continue
  assert pin(ROOT/op['path'])==op;o=read(ROOT/op['path']);s=read(ROOT/seal['input']['path']);c=s['config'];ct=s['ct'];case=[]
  if o['status']=='SAT':valid(o,c,ct);n+=sum(map(len,ct));case.append('full')
  for tag in ('certified_prefix','prefix_witness'):
   if tag not in o:continue
   w=o[tag];wanted=[r[:len(rr)]for r,rr in zip(ct,w['plaintext'])];assert replay(c,resultkey(w),w['sigma'],w['plaintext'])==wanted;partial+=sum(map(len,w['plaintext']));case.append(tag)
  if case:rows.append(dict(tag=p.stem,checks=case,status='PASS'))
 from cs1213_sources import source_packet
 plants=[]
 for p in sorted((G/'answers').glob('*.json')):
  a=read(p)
  if 'ciphertext'not in a or'config'not in a:continue
  c=a['config'];assert replay(c,a['key'],a['sigma'],a['plaintext'])==a['ciphertext']
  if 'source_seed'in a:
   pt,prov=source_packet(a['language'],a['source_seed'],book=a['book']);k,sg=draw(a['key_seed'],c);assert(pt,prov,k,sg)==(a['plaintext'],a['provenance'],a['key'],a['sigma']);plants.append(p.name)
 old=read(R/'PINS1213.json');assert all(pin(ROOT/x['path'])==x for x in old['pins'])
 dump('REPLAY1213',dict(utc=utc(),status='PASS',full_returned_cells=n,partial_returned_cells=partial,returned_rows=rows,source_key_seed_replays=plants,preserved_pins=len(old['pins']),method='Closed prefix vowel sums, direct public switch formulas, literal rank counts over all83 physical sites and literal body powers. No native state, rank or emission lookup participates. Both legal complete texts re-encrypt under their own keys before residual equivalence is credited.'))
if __name__=='__main__':main()
