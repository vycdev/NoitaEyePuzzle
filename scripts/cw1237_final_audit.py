"""Finite accounting checks and matched-parent summary after the menu stops."""
from cw1237_common import *
def main():
 setup();clock('final_accounting_audit');state=read(G/'menu_state.json');cap=read(R/'FREEZE_MENU1237.json')['cap_C'];checked=[]
 for tag,row in state.items():
  p=ROOT/row['output']['path'];assert pin(p)==row['output'];o=read(p);assert o['status']==row['status']
  if o['status']=='UNSAT':
   assert o['all_orientations_complete']and len(o['attempts'])==16
   assert all(a['status']in('ROOT_UNSAT','INFEASIBLE')for a in o['attempts'])
  checked.append(dict(id=tag,status=o['status'],output_hash_verified=True))
 matched=[]
 for i in range(4):
  a=state.get(f'menu_real_{i:04}');b=state.get(f'menu_decoy_{i:04}');ps=[state.get(f'menu_parent{p}_{i:04}')for p in range(4)];statuses=[x['status']if x else'UNRUN'for x in[a,b,*ps]];matched.append(dict(index=i,real=statuses[0],decoy=statuses[1],parents=statuses[2:],complete=all(s in('SAT','UNSAT')for s in statuses),cap=cap))
 from cw1237_menu import summary
 entries=[dict(index=i,bank='TEST',real_id=str(i))for i in range(5)]
 def row(s,kind):return dict(status=s,kind=kind)
 cases=[]
 for st,expected in [({},0),({'menu_real_0000':row('UNSAT','real')},0),({'menu_real_0000':row('CAPPED','real'),'menu_decoy_0000':row('UNSAT','decoy')},0),({'menu_real_0000':row('UNSAT','real'),'menu_decoy_0000':row('UNSAT','decoy')},1)]:
  actual=summary(st,entries)['complete_equal_prefix'];assert actual==expected;cases.append(dict(expected=expected,actual=actual))
 st={f'menu_{k}_{i:04}':row('SAT'if k=='real'else'UNSAT',k)for i in range(4)for k in('real','decoy')};assert summary(st,entries)['MENU_EXCESS'];st['menu_decoy_0002']['status']='CAPPED';assert not summary(st,entries)['MENU_EXCESS']and summary(st,entries)['complete_equal_prefix']==2
 dump('MATCHED_CONTRAST1237',dict(utc=utc(),status='PASS',rows=matched,rule='Compare the same frozen opening at the same cap in Eye and each structural parent. Capped or unrun companions remain unevaluable; no population rate inference.',all_decided_first4=all(x['complete']for x in matched)))
 dump('OUTPUT_ACCOUNTING_AUDIT1237',dict(utc=utc(),status='PASS',rows=checked,all_UNSAT_have16complete_orientation_proofs=True,finite_prefix_checks=len(cases)+2,caps_remain_UNKNOWN=True))
 print('Output hashes, exact UNSAT accounting and6prefix checks PASS')
if __name__=='__main__':main()
