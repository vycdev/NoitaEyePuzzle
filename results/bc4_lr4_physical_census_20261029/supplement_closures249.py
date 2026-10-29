"""Additional closure enumeration only; preserves the frozen ten-second result."""
from census import *
from run249 import verify
clock('supplemental longer closure enumeration before');verify();v=read('SUPPLEMENT_VALIDATION249.json');unknown=[x for x in v['structures'] if x['closure_status']=='UNKNOWN'];q=writer.read(GEN/'main_packets.jsonl');out=GEN/'supplement_long_closures.jsonl'
with out.open('x') as f:
 for x in unknown:
  clock(f"additional closure start {x['trial']} {x['arm']} control={x['control']}")
  z=next(z for z in q if (z['trial'],z['id'],z['control'])==(x['trial'],x['arm'],x['control']))
  count,status,nodes=redcard.closures(z['S'],red.detect(z['S']),limit=0,seconds=300)
  assert count>=69
  row=dict(trial=x['trial'],arm=x['arm'],control=x['control'],frozen_10_second_status=x['closure_status'],frozen_10_second_count=x['closures_count'],supplemental_seconds=300,count=count,status=status,nodes=nodes)
  f.write(json.dumps(row)+'\n');f.flush()
  clock(f"additional closure checkpoint {x['trial']} {x['arm']} control={x['control']} status={status}")
clock('supplemental longer closure enumeration checkpoint')
