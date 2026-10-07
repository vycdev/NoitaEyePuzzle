import json
from pathlib import Path
root=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_finnish_screen_v2')
for name in ['EVENTS.json','KERNELS.json','RESULT.json','STARTED.json','finnish_letters_verdicts.json','finnish_spaces_verdicts.json','folded_ascii_letters_verdicts.json','folded_ascii_spaces_verdicts.json']:
    value=json.loads((root/name).read_text(encoding='utf-8'))
    if isinstance(value,dict): print(name,'dict',list(value.keys()),'len',len(value))
    elif isinstance(value,list): print(name,'list',len(value),'firsttype',type(value[0]).__name__ if value else None,'firstkeys',list(value[0]) if value and isinstance(value[0],dict) else None)
    else: print(name,type(value).__name__,repr(value)[:200])
