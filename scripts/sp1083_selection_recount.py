"""Recompute the frozen selector over every saved full-length legal set,
including capped enumerations. Never read an Eye input packet.
"""
from sp1083_common import *
def main():
 clock('stage4_selection_recount_before');tables={};count=empty=partial=0
 with numerical_slot():
  import numpy as np
  for sp in sorted(R.glob('*_OUTPUT_SEAL1083.json')):
   data=read(R/sp.name.replace('_OUTPUT_SEAL1083.json','_INPUT_SEAL1083.json'));kind=data['kind'];A={'A27':27,'FI29':29,'EN32':32}[kind]
   if kind not in tables:tables[kind]=np.load(G/f'selector_{kind}.npy')
   lp=tables[kind]
   def score(w):return math.fsum(float(lp[((a*A+b)*A+c)*A+d])for r in w['text']for a,b,c,d in zip(r,r[1:],r[2:],r[3:]))
   for call in read(sp)['calls']:
    pinout=call['call']['output'];pins=call['selection'];assert sha(ROOT/pinout['path'])==pinout['sha256'];assert sha(ROOT/pins['path'])==pins['sha256'];obj=read(ROOT/pinout['path']);chosen=read(ROOT/pins['path'])
    if not obj['witnesses']:assert chosen==dict(selected=None,score=None);empty+=1;continue
    expected=min(obj['witnesses'],key=lambda w:(-score(w),w['key'],w['naming'],w['text'],w.get('c',[])));assert chosen['selected']==expected and chosen['score']==score(expected);count+=1;partial+=int(obj['status']!='COMPLETE')
 write(R/'SELECTION_RECOUNT1083.json',dict(selected_sets=count,empty_sets=empty,capped_sets_with_valid_frozen_selection=partial,mismatches=0,no_unvisited_class_optimum_claim=True));clock('stage4_selection_recount_complete',selected=count,empty=empty,partial=partial);checkpoint('verify every sealed selector output including partial censuses')
if __name__=='__main__':main()
