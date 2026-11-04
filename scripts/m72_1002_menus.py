"""Finish frozen menus when the corrected representations have empty support."""
from m72_1002_common import *
from m72_1002_counts import d1
from m72_1002_tree import prefix

def main():
 clock('stage2_menu_finish_before');counts=read(R/'COUNTS1002.json');assert counts['finished']and len(counts['cells'])==90
 assert all(x['counts']['total']==0 for x in counts['cells']if x['representation']!='R0')
 arms=[]
 for A in [27,30]:
  real=[];reserved=[]
  if A==27:
   for e in read(G/'reproduced1000_menu.json')['real']:
    e.update(id='HIST1000:'+e['id'],source='KAL_EN',representation='R0',A=A,kind='real');real.append(e)
   rows=read(G/'windows_KAL_EN_R0_27.json');es,_,_=prefix(rows,1002)
   # Original1000 IDs are physical source line IDs, whereas the new extractor
   # assigns ordinal start IDs. Crib strings and canonical order must agree.
   assert [e['prefixes']for e in es[:1000]]==[e['prefixes']for e in real]
   for e in es[1000:]:e.update(id='POWER_HOLDOUT:'+e['id'],source='KAL_EN',representation='R0',A=A,kind='real');reserved.append(e)
   assert len(reserved)==2
  m=dict(real=real,D1=d1(real,A),D2=[]);write(G/f'menu_A{A}.json',m);write(G/f'power_reserved_A{A}.json',reserved)
  arms.append(dict(A=A,model='M61_A4',shape=SHAPES['A4'],real=len(real),D1=len(m['D1']),D2=0,required_decoys=math.ceil(len(real)/10),menu_sha256=sha(G/f'menu_A{A}.json'),reserved_sha256=sha(G/f'power_reserved_A{A}.json'),order='Unchanged1000 historical canonical block, followed by its paired D1 decoys',historical_1000_included=A==27,admission='POWER_READY'if real else'NO_ENTRIES',new_R1_R2_entries=0))
 write(R/'MENU1002.json',dict(arms=arms,rules_sha256=sha(R/'RULES1002.md'),counts_sha256=sha(R/'COUNTS1002.json'),amendment='Post-census pre-power empty-arm branch handling; no count/search/acceptance change',frozen_before_power=True))
 clock('stage2_counts_checkpoint',cells=90,arms=arms)
if __name__=='__main__':main()
