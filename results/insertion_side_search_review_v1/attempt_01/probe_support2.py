import json,collections
from pathlib import Path
p=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\insertion_side_eye_exploration_v1')
rep=json.loads((p/'REPRESENTATION.json').read_text(encoding='utf-8-sig')); res=json.loads((p/'RESULT.json').read_text(encoding='utf-8-sig'))
for c in res['cases']:
 inv=json.loads((p/f"inventory_{c['inventory']}.json").read_text(encoding='utf-8-sig')); bits=inv['side_bits'];ranks=[]
 for v in rep['vertices']:
  b=v['coefficients']; a=(82-sum(b))//2
  ranks.append(a+sum(x*y for x,y in zip(b,bits)))
 counts=collections.Counter(ranks); m=c['inventory']
 print('m',m,'savedmatch',ranks==c['ranks_by_vertex'],'support',c['support'],'unique',len(counts),'rows in topm',sum(x<m for x in ranks),'distinct topm',len([x for x in counts if 0<=x<m]),'out of bounds',sum(not 0<=x<83 for x in ranks),'uncovered',c['uncovered_rows'],'distinct outside topm',len([x for x in counts if x>=m]),'rows outside topm',sum(v for x,v in counts.items() if x>=m),'freqs top',counts.most_common(8))
