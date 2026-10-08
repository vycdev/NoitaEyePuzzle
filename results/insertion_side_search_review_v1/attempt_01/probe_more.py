import json
from pathlib import Path
p=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\insertion_side_eye_exploration_v1')
for name in ['REPRESENTATION.json','RESULT.json']:
 x=json.loads((p/name).read_text(encoding='utf-8-sig')); print('\n',name)
 for k,v in x.items():
  if isinstance(v,list): print(k,'list',len(v),'sample',repr(v[0])[:1200] if v else '')
  elif isinstance(v,dict): print(k,'dict',len(v),'keys',list(v)[:20])
  else: print(k,repr(v)[:500])
for name in ['inventory_20.json','inventory_26.json','inventory_30.json']:
 x=json.loads((p/name).read_text(encoding='utf-8-sig')); print('\n',name,{k:(len(v) if isinstance(v,list) else v) for k,v in x.items()}); print('best support',x['best_support']); print('bits len',len(x['side_bits']),repr(x['side_bits'])[:200]); print('restart minima',x['restart_minima'][:4])
