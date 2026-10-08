import json,collections
from pathlib import Path
p=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\insertion_side_eye_exploration_v1'); rep=json.loads((p/'REPRESENTATION.json').read_text(encoding='utf-8-sig')); res=json.loads((p/'RESULT.json').read_text(encoding='utf-8-sig'))
for c in res['cases']:
 b=json.loads((p/f"inventory_{c['inventory']}.json").read_text(encoding='utf-8-sig'))['side_bits']; cnt=collections.Counter((82-sum(v['coefficients']))//2+sum(x*y for x,y in zip(v['coefficients'],b)) for v in rep['vertices']); m=c['inventory']; top=cnt.most_common(m); covered=sum(n for _,n in top); print(m,'topm covered',covered,'uncovered',406-covered,'supportunique',len(cnt),'topm distinct',len(top))
