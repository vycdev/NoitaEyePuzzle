import json,statistics
from pathlib import Path
D=Path(__file__).resolve().parent
z=json.loads((D/'COMPARISONS.json').read_text()); rows=json.loads((D/'generated/main_measurements.json').read_text())
lines=[]
for a in ('B0','RI3','STB','CGE'):
 for suffix in ('','_NULL'):
  q=[x for x in rows if x['id']==a+suffix]; tr=[x['tree']['tree_distance'] for x in q]; bi=[x['tree']['binary_fraction'] for x in q]; mask=[x['mask_agreement'] for x in q]
  lines.append(f"{a+suffix}: tree distance [{min(tr):.9f}, {max(tr):.9f}]; binary fraction [{min(bi):.9f}, {max(bi):.9f}]; mask agreement [{min(mask)}, {max(mask)}]; exact masks {sum(x['mask_exact'] for x in q)}/32; exact trees {sum(x==0 for x in tr)}/32.")
for a in ('RI3','STB','CGE'):
 v=z[a];b=v['vs_B0'];n=v['vs_null'];lines.append(f"{a}: B0 mean {b['mean']:.9f}, wins/losses/ties {b['wins']}/{b['losses']}/{b['ties']}, p {b['p']:.12g}, bootstrap [{b['ci'][0]:.9f}, {b['ci'][1]:.9f}]; own-null mean {n['mean']:.9f}, ratio {v['specificity_ratio']:.9f}, verdict {v['verdict']}.")
(D/'NUMERICAL_PROSE.txt').write_text('\n'.join(lines)+'\n')
