"""Deterministic physical seed replay, with exact frequency audit kept separate.

The pre-registered generator and packet counts are unchanged. Tail arithmetic
is checked by rw1264_validate with rational numbers, avoiding false failures
from comparing two differently ordered floating expressions with ==.
"""
from rw1264_common import *
def main():
 clock('replay_before');assert read(R/'VALIDATION.json')['all_passed'];checked=[]
 cells=read(R/'MAIN_CELLS.json')['cells']
 for cell in cells:
  book=next(b for b in fresh_sources() if b['id']==cell['book']);use_book(book)
  assert pin(ROOT/cell['bulk']['path'])==cell['bulk']
  stored=read(ROOT/cell['bulk']['path'])
  for i in (0,2048,4095):
   counts,meta,pt,q,U,ct=fresh_packet(cell['kind'],book,i,'main')
   assert stored[i]==dict(index=i,counts=counts,**meta)
   assert decode(ct,U,q)==pt
   assert physical_returns(pt,inverse(q),U)==ct
   assert counts==independent(ct)
   for w in WINDOWS['S3']:
    assert isomorph(ct[w['i']][w['s']:w['s']+w['n']],ct[w['j']][w['t']:w['t']+w['n']])
   checked.append(dict(book=cell['book'],kind=cell['kind'],index=i,roundtrip=True,physical=True,window_checks=18))
 dump('REPLAY',dict(all_passed=True,stage='main',packets=len(checked),physical_characters=len(checked)*sum(L),window_checks=18*len(checked),independent_p_values=True,p_value_audit='VALIDATION.json exact-rational counts',rows=checked))
 clock('replay_checkpoint',packets=len(checked),all_passed=True)
if __name__=='__main__':main()
