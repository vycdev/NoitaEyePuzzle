"""Full-size physical faults under an exactly supplied puzzle key and naming."""
from np1174_pilot import *
rows=[]
for name in ('POLEFIX17','TRIADIC17'):
 a=read(G/f'answers/dev_{name}_0.json')
 for i,(b,t) in enumerate(((0,0),(8,112))):
  ct=[row.copy() for row in a['ciphertext']];ct[b][t]=(ct[b][t]+1)%83
  assert physical(name,a['key'],a['sigma'],a['plaintext'])!=ct
  o,r=call(dict(name=name,ct=ct,crib=a['plaintext'],supplied_key=a['key'],supplied_sigma=a['sigma']),f'physical_fault_{name}_{i}',120);assert o['status']=='UNSAT';rows.append(dict(design=name,fault=i,cell=[b,t],status=o['status'],proof='Supplied complete key, naming and plaintext have a unique forward output; this cell differs by1mod83',receipt=r))
write(R/'PHYSICAL_FAULTS1174.json',dict(status='PASS',rows=rows))
