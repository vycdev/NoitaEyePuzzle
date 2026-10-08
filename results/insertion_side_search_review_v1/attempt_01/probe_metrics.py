import json
from pathlib import Path
p=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\insertion_side_eye_exploration_v1')
r=json.loads((p/'RESULT.json').read_text(encoding='utf-8-sig'))
for c in r['cases']:
 print('case',{k:v for k,v in c.items() if k!='ranks_by_vertex'},'rankslen',len(c['ranks_by_vertex']),'rankhead',c['ranks_by_vertex'][:12])
rep=json.loads((p/'REPRESENTATION.json').read_text(encoding='utf-8-sig'))
print('body names',[(x[0],len(x[1]),x[1][0]) for x in rep['body_rows']]);print('taglabels',rep['side_tag_labels'][:8],rep['side_tag_labels'][-8:]); print('vertex event total',sum(len(v['events']) for v in rep['vertices']))
