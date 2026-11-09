"""Late exposed component diagnostic; no earlier call is regraded."""
from m1r1210_tail import *
def main():
 clock('late_offset_component_probe');assert read(R/'PROJECTION1210.json')['status']=='COMPLETE';cfgs={c['name']:c for c in read(R/'FREEZE_JOB1210.json')['runtime']['designs']};rows=[]
 dump('OFFSET_FREEZE1210',dict(utc=utc(),engine=pin(ENGINE),cap_each=60,order=['M1_BEATTY17_EN','M1_BEATTY17_FI','M1_STERN17_EN','M1_STERN17_FI'],supplied='P,rank,multiplier,power,shift',unknown='all5active body offsets,all27tau,sharedS83',inputs='Same exposed1206developmentplants',old_extension_1800s_NOT_RUN_TIME_preserved=True,gate_credit=False,Eye_inputs_opened=0))
 for name,base in [('M1_BEATTY17',1),('M1_STERN17',2)]:
  for i in range(2):
   if not room(60):rows.append(dict(design=name,case=i,status='NOT_RUN_TIME'));continue
   a=read(ROOT/f'generated/bp1206/answers/dev3_{name}_{i}.json');cfg=cfgs[name];small=fixed(cfg,a['key']);small['body_offsets']=cfg['body_offsets'];o=xcall(small,a['ciphertext'],60,f'offset_probe_{name}_{i}',base=base);assert o['status']!='UNSAT','FAILED_CONTROL: planted affine witness rejected';row=dict(design=name,case=i,status=o['status'],seconds=o['seconds'],correct=None,nodes=o.get('nodes'),propagations=o.get('propagations'),cap=60)
   if o['status']=='SAT':
    q=o['solutions'][0];verify(q,cfg,a['ciphertext']);row.update(correct=sum(x==y for rr,ss in zip(q['plaintext'],a['plaintext'])for x,y in zip(rr,ss)),total=1027,all_nine_reencrypted=True,equivalence_certified=True)
   rows.append(row);dump('OFFSET_PROBE1210',dict(status='RUNNING',rows=rows,Eye_inputs_opened=0));print(name,i,row,flush=True)
 dump('OFFSET_PROBE1210',dict(utc=utc(),status='COMPLETE',rows=rows,Eye_inputs_opened=0,no_gate_credit=True));checkpoint('late supplied-affine free-offset component diagnostics')
if __name__=='__main__':main()
