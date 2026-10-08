import json
from pathlib import Path
root=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\insertion_side_eye_exploration_v1')
for name in ['STARTED.json','EXECUTION.json','REPRESENTATION.json','RESULT.json','inventory_20.json','inventory_26.json','inventory_30.json']:
 value=json.loads((root/name).read_text(encoding='utf-8-sig'))
 if isinstance(value,dict): print(name,'dict',list(value.keys()))
 elif isinstance(value,list): print(name,'list',len(value),'first',repr(value[0])[:250] if value else None)
 else: print(name,type(value).__name__)
text=(root/'coefficients.txt').read_text(encoding='utf-8-sig')
print('coefficients.txt chars',len(text),'lines',len(text.splitlines()),'head',repr('\n'.join(text.splitlines()[:8])))
for name in ['inventory_20.json','inventory_26.json','inventory_30.json']:
 x=json.loads((root/name).read_text(encoding='utf-8-sig'))
 print('sample',name,repr(x[0])[:500] if isinstance(x,list) and x else (list(x.items())[:1] if isinstance(x,dict) else None))
