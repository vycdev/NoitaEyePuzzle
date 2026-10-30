from common599 import *
import copy,collections
import study599 as T
from finalizer599 import row

def main():
 clock('stage1_extended_finalizer_before');base=T.score(T.rows(G/'physical/packets.jsonl')[0]);out=[]
 for n in (64,128):
  scale=n//64
  for c in T.CELLS:
   for branch in ('DOUBLES_KILL','FLOOR_KILL','NULL_REACHES','CANDIDATE','PARTIAL_shape','PARTIAL_corner','FLOOR_TRADEOFF','NONE','NONE_nonsignificant_corner'):
    j=(0 if branch=='FLOOR_KILL' else 20 if branch=='FLOOR_TRADEOFF' else 40)*scale
    cs=(12 if branch=='CANDIDATE' else 6 if branch=='PARTIAL_corner' else 1 if branch in ('PARTIAL_shape','FLOOR_TRADEOFF','NONE','NONE_nonsignificant_corner') else 0)*scale
    ks=(2 if branch in ('PARTIAL_shape','FLOOR_TRADEOFF','NONE') else 0)*scale
    rs=[]
    for t in range(n):rs.extend([row(base,c,t,t<j,t<cs,branch in ('PARTIAL_shape','FLOOR_TRADEOFF'),branch=='DOUBLES_KILL' and t==0),row(base,'K0',t,t<40*scale,t<ks),row(base,c+'_NULL',t,t<40*scale,False)])
    p=G/'finalizer'/f'{c}_{n}_{branch}.json';p.write_text(json.dumps(rs,sort_keys=True));rs=json.loads(p.read_text());z=T.aggregate(rs,n);v=T.finish(rs,z,[c]);expected=branch.split('_shape')[0].split('_corner')[0].replace('NONE_nonsignificant','NONE');assert v['verdict']==expected,(n,c,branch,v)
    report=T.table(z);serialized=json.loads(json.dumps(dict(aggregate=z,verdict=v,table=report),sort_keys=True));assert serialized['table']==T.table(serialized['aggregate']);assert T.table(dict(reversed(list(z.items()))))==report
    p.with_suffix('.summary.json').write_text(json.dumps(serialized,sort_keys=True));out.append(dict(n=n,cell=c,branch=branch,verdict=v['verdict'],weights=v['weights']))
 guard=[]
 for branch in ('GUARD_MAIN_CAUSE','GUARD_CONTRIBUTES','GUARD_NOT_MAIN_CAUSE','UNRESOLVED','GUARD_QUESTION_VOID'):
  rs=[]
  for t in range(64):
   kh=t<48;qh=t<16;nh=t<(40 if branch=='GUARD_MAIN_CAUSE' else 24 if branch=='GUARD_CONTRIBUTES' else 16)
   if branch=='UNRESOLVED':kh=t<18;qh=t<16;nh=16<=t<32
   if branch=='GUARD_QUESTION_VOID':kh=t<16;qh=t<32;nh=t<48
   for c,h in [('K0',kh),('QT_TC6_3',qh),(T.NG,nh)]:rs.append(row(base,c,t,h,False,double=c==T.NG))
  p=G/'finalizer'/f'{branch}.json';p.write_text(json.dumps(rs,sort_keys=True));reloaded=json.loads(p.read_text());z=T.aggregate(reloaded,64);report=T.table(z);g=T.guard_report(reloaded);assert g['verdict']==branch,(branch,g)
  assert T.table(json.loads(json.dumps(z,sort_keys=True)))==report;guard.append(dict(branch=branch,result=g))
 # Legacy599 renderer's sorted JSON row failure: same numeric values and table-line multiset, now one fixed row list.
 old=ROOT/'results/marathon32_structural_no_double_20261030/generated/finalizer/SND_0_DOUBLES_KILL.summary.json'
 fixture=json.loads(old.read_text());before=fixture['table'];after=T.table(fixture['aggregate']);assert collections.Counter(before.splitlines())==collections.Counter(after.splitlines())
 save('FORMAT_REPAIR.json',dict(status='PASS',formatting_repairs=1,logic_numerical_repairs=0,values_identical=True,table_line_multiset_identical=True,old_fixture=pin(old),row_order=T.ROW_ORDER,description='Replace dictionary iteration with frozen row list. Old599 failing fixture has identical numeric values and table-line multiset; serialized rerender is now identical.'))
 save('EXTENDED_FINALIZER_FIXTURES.json',dict(status='PASS',main_fixtures=out,guard_fixtures=guard,all_actual_arms=True,sizes=[64,128],empty_dictionary_order_rebuild=True))
 save('CONTROLS.json',dict(status='PASS',logic_numerical_repairs=0,formatting_repairs=1,receipts=['ENCODER_CONTROLS.json','ISOMORPH_CONTROLS.json','PHYSICAL_CONTROLS.json','GUARD_TOY_CONTROLS.json','GUARD_MEASURABLE.json','FULL_FINALIZER_FIXTURES.json','EXTENDED_FINALIZER_FIXTURES.json']))
 clock('stage1_complete')
if __name__=='__main__':main()
