"""Validate existing extreme return-count controls; no additional draws or tests."""
from rw1264_common import *
def main():
 clock('tail_replay_before');cells=read(R/'MAIN_CELLS.json')['cells'];checked=[]
 for lang in ('en','fi'):
  for kind in KINDS:
   selected=None
   for cell in cells:
    if cell['lang']!=lang or cell['kind']!=kind:continue
    for row in read(ROOT/cell['bulk']['path']):
     if selected is None or row['counts']['S3'][2]>selected[1]['counts']['S3'][2]:selected=(cell,row)
   cell,row=selected;book=next(b for b in fresh_sources() if b['id']==cell['book']);use_book(book)
   counts,meta,pt,q,U,ct=fresh_packet(kind,book,row['index'],'main')
   assert row==dict(index=row['index'],counts=counts,**meta)
   assert decode(ct,U,q)==pt and physical_returns(pt,inverse(q),U)==ct
   assert independent(ct)==counts
   if kind!='C0nd':
    T=[[(x-1)%N for x in u] for u in U]
    assert (legal(T) if kind=='L1249' else wide_legal(T,N,A,int(kind[1:])))
    assert physical(pt,T,q)==ct
   checked.append(dict(lang=lang,kind=kind,book=book['id'],index=row['index'],seed=meta['seed'],S3_G4=counts['S3'][2],roundtrip=True,physical=True,legal_key=True))
 dump('TAIL_REPLAY',dict(all_passed=True,selection='One maximum-G4 existing main packet per law/language; validation only, no new draws, estimator change or rejection claim.',packets=len(checked),physical_characters=len(checked)*sum(L),rows=checked))
 clock('tail_replay_checkpoint',packets=len(checked),all_passed=True)
if __name__=='__main__':main()
