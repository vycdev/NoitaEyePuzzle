"""Post-hoc synthetic null completion, preserving the original frozen FAIL.

This diagnostic uses the same600s cap as gate plants. It awards no fresh gate
credit and changes neither solver code nor the frozen Eye legality schedule.
One numerical worker; the serial Eye stage may use the second allowed worker.
"""
from np1174_pilot import *
def main():
 clock('supplemental_null_completion_before',posthoc=True);rows=[];gate=read(R/'OWNER_GATE1174.json')
 for g in gate['rows']:
  for r in g.get('outputs',[]):
   if not r['null'] or r['status']!='CAPPED':continue
   i=r['case'];tag=f"gate_{g['design']}_{g['rung']}_{i}_null";spec=read(G/f'inputs/{tag}.json');spec.pop('seconds',None)
   o,new=call(spec,'supplemental_600s_'+tag,600);new.update(design=g['design'],rung=g['rung'],case=i,original_status='CAPPED',original_cap=120,new_cap=600,gate_credit=False);rows.append(new)
   if o['status']=='SAT':print('SUPPLEMENTAL_NULL_TEXT',json.dumps([''.join(ABC[a] for a in row) for row in o['plaintext']]),flush=True)
 obj=dict(posthoc=True,gate_credit=False,original_gate=pin(R/'OWNER_GATE1174.json'),selection='Exactly the original capped matched nulls; same puzzle solver/input/crib,600s instead of120s. Original output seals and verdict preserved. This does not replace a fresh equal-budget gate.',rows=rows)
 tmp=G/'tmp/supplemental_null_completion.json';write(tmp,obj);tmp.replace(R/'SUPPLEMENTAL_NULL_COMPLETION1174.json');clock('supplemental_null_completion_complete',posthoc=True)
if __name__=='__main__':main()
