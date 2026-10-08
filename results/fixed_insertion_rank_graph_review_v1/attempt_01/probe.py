import json
from pathlib import Path
root=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_rank_graph_v3')
for name in ['controls.json','REPORT.json','STARTED.json','EXECUTION.json']:
    value=json.loads((root/name).read_text(encoding='utf-8'))
    if isinstance(value,dict): print(name,'dict',list(value.keys()))
    elif isinstance(value,list): print(name,'list',len(value),'firsttype',type(value[0]).__name__ if value else None,'firstkeys',list(value[0]) if value and isinstance(value[0],dict) else None)
    else: print(name,type(value).__name__)
text=(root/'SUMMARY.md').read_text(encoding='utf-8')
print('SUMMARY.md chars',len(text),'first_lines',repr('\n'.join(text.splitlines()[:8])))
