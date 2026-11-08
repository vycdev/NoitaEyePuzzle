"""Exposed matched speed comparison; outputs seal before answer grading."""
from pfx1209_models import *
from pfx1209_engine import calls
def main():
 clock('stage3_start');entries=[]
 for l in ('EN','FI'):entries.append(('matched_'+l,read(ROOT/f'generated/m106_1204/inputs/pilot_PFXCOUNT7_R_{l}_export.json'),600))
 outs=calls(entries,'matched_R');dump('MATCHED_OUTPUT_SEAL1209',dict(utc=utc(),seals=[pin(R/f'SEAL_{e[0]}.json')for e in entries],all_before_answers=True));base={x['language']:x for x in read(R/'PROFILE1209.json')['rows']if x['rung']=='R'};rows=[]
 for l,e,o in zip(('EN','FI'),entries,outs):
  assert o['status']!='UNSAT','FAILED_CONTROL: exposed legal plant rejected'
  depth=0
  if 'certified_prefix'in o:
   q=o['certified_prefix'];nn=list(map(len,q['plaintext']));valid(q,e[1]['config'],[r[:n]for r,n in zip(e[1]['ct'],nn)]);depth=sum(nn)
  if o['status']=='SAT':valid(o,e[1]['config'],e[1]['ct']);depth=1027
  g=grade(o,e[1]['config'],read(ROOT/f'generated/m106_1204/answers/pilot_PFXCOUNT7_R_{l}.json'),600)
  rate=o.get('global_settings',0)/o['seconds'];b=base[l];rows.append(dict(language=l,status=o['status'],seconds=o['seconds'],certified_depth=depth,baseline_certified_depth=b.get('certified_depth',1),global_settings=o.get('global_settings'),tuples_per_second=rate,baseline_tuples_per_second=b['tuples_per_second'],progress_ratio=rate/b['tuples_per_second'],grade=g,profile={k:v for k,v in o.get('profile',{}).items()if k not in ('nodes_by_depth','dead_by_depth')},frozen=o.get('frozen')))
 ok=any(x['grade']['gate_success']for x in rows)or all(x['progress_ratio']>=3 or x['certified_depth']>=3*x['baseline_certified_depth']for x in rows)
 dump('MATCHED1209',dict(utc=utc(),status='SUCCESS'if ok else'NO_MATCHED_ACCELERATION',rows=rows,success=ok,exposed_descriptive=True,no_gate_credit=True));clock('stage3_complete');checkpoint('stage3 exposed matched acceleration '+('success'if ok else'not demonstrated'))
if __name__=='__main__':main()
