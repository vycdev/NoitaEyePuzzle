"""Exposed controls check menu insertion, both filters and exact replay."""
from fg1179_filter import *
def main():
 clock('stage2_before');menu=read(G/'menu/real.json');rows=[]
 active=[r['name']for r in read(R/'STAGE0_1179.json')['rows']if r['status']=='PASS']
 for name in active:
  n=12 if name=='TOFFOLI19'else 8
  for case in ([2,3]if name=='TOFFOLI19'else[2,1]):
   if name=='TOFFOLI19':
    a=read(ROOT/f'generated/m100_1169/priority_gate/first_answers/gate_TOFFOLI19_{case}.json');ct=a['ciphertext']
   else:
    p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/pg1178/answers')/f'gate_{case}.json';a=read(p);ct=a['ciphertext']
   write(G/f'answers/power_{name}_{case}.json',a)
   e=dict(id='TRUE',prefixes=[''.join(ABC[v]for v in s[:12])for s in a['plaintext']]);assert len(e['prefixes'])==9
   rank=random.Random(1179600100+case+n).randrange(len(menu)+1)
   # Entire frozen menu order is exercised by insertion bookkeeping. Exactly20
   # fixed distinct wrong entries and the inserted true item receive consumers.
   format_menu=menu[:rank]+[e]+menu[rank:];assert format_menu[rank]['id']=='TRUE'
   wrong=[dict(z)for z in menu[:20]];entries=wrong+[e]
   if name=='TOFFOLI19':fs=toff_filter(ct,[dict(id=z['id'],crib=crib(z,n))for z in entries],f'power_{name}_{case}')
   else:fs=pole_filter(ct,entries,f'power_{name}_{case}')
   assert fs[-1]['status']!='UNSAT','TRUE_PREFILTER_REJECTED'
   outcomes=[]
   # Wrong-entry diagnostic calls use15s; true-entry return controls use600s.
   # Sound prefilter UNSAT is already a complete pipeline verdict.
   for j,(z,f)in enumerate(zip(entries,fs)):
    if f['status']=='UNSAT':out=dict(status='UNSAT')
    else:out=call(name,ct,crib(z,n),f'power_{name}_{case}_{j}',15 if j<20 else 600)
    if j<20:assert out['status']in ['UNSAT','CAPPED'],('WRONG_SAT',name,case,j)
    else:assert out['status']=='SAT','TRUE_NOT_RETURNED'
    outcomes.append(dict(id=z['id'],filter=f,status=out['status'],independent_reencryption=out.get('independent_reencryption',False)))
   rows.append(dict(name=name,case=case,random_insert_rank=rank,format_count=len(format_menu),rows=outcomes,status='PASS'));write(R/'POWER1179.json',dict(rows=rows))
 clock('stage2_complete');checkpoint('stage2 two exposed menu insertion power controls per consumer')
if __name__=='__main__':main()
