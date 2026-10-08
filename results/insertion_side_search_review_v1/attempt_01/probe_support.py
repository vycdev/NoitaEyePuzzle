import json
from pathlib import Path
p=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\insertion_side_eye_exploration_v1')
rep=json.loads((p/'REPRESENTATION.json').read_text(encoding='utf-8-sig')); res=json.loads((p/'RESULT.json').read_text(encoding='utf-8-sig'))
for c in res['cases']:
 inv=json.loads((p/f"inventory_{c['inventory']}.json").read_text(encoding='utf-8-sig')); bits=inv['side_bits']; ranks=[]
 for v in rep['vertices']:
  ranks.append(v['coefficients'][0]+sum(x*b for x,b in zip(v['coefficients'][1:],bits)))
 print('m',c['inventory'],'true ranks match saved',ranks==c['ranks_by_vertex'],'unique',len(set(ranks)),'within [0,m)',sum(r<c['inventory'] for r in ranks),'within [0,83)',sum(0<=r<83 for r in ranks),'outside range',sum(not(0<=r<83) for r in ranks),'uncovered rows saved',c['uncovered_rows'],'most freq',sorted({r:ranks.count(r) for r in set(ranks)}.items(),key=lambda x:-x[1])[:5])
