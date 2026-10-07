import json,base64
from pathlib import Path
p=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_finnish_screen_v2')
ev=json.loads((p/'EVENTS.json').read_text())['events']
ks=json.loads((p/'KERNELS.json').read_text())
for k in ks[:5]:
 b=base64.b64decode(k['pattern_base64'])
 print(k['id'],len(b),list(b[:30]),k['verdict'])
for name in ['finnish_letters_verdicts.json','finnish_spaces_verdicts.json','folded_ascii_letters_verdicts.json','folded_ascii_spaces_verdicts.json']:
 a=json.loads((p/name).read_text()); print(name,a[0],a[-1], 'len',len(a))
print('events',len(ev),'sample event keys',ev[0].keys(),'labels',len(json.loads((p/'EVENTS.json').read_text())['labels']))
