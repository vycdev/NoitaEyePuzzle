import hashlib,json,random
from pathlib import Path
root=Path('results/insertion_joint_gate_v1/attempt_02')
menu=json.loads((root/'STARTED.json').read_text(encoding='utf-8-sig'))
assert menu['status']=='FROZEN_BEFORE_ENUMERATION'
cases=[]
for N in (5,7):
 seed={5:2026100805,7:2026100807}[N]; rng=random.Random(seed); k=(N-1)//2
 for ci in range(32):
  bodies=[[0]+[rng.randrange(N) for _ in range(5)] for _ in range(3)]
  cases.append({'N':N,'k':k,'seed':seed,'case':ci,'cipher_bodies':bodies})
(root/'controls.json').write_text(json.dumps(cases,separators=(',',':'))+'\n',encoding='utf-8')
(root/'GENERATION.json').write_text(json.dumps({'status':'GENERATED_BEFORE_ANALYSIS','generator_source':'inline frozen menu procedure in STARTED.json','input_menu_sha256':hashlib.sha256((root/'STARTED.json').read_bytes()).hexdigest(),'controls_sha256':hashlib.sha256((root/'controls.json').read_bytes()).hexdigest(),'cases':len(cases),'body_count_per_case':3,'events_per_case':18},indent=2)+'\n',encoding='utf-8')
print('generated',len(cases),hashlib.sha256((root/'controls.json').read_bytes()).hexdigest())

