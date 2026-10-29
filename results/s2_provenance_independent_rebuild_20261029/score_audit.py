import json
from collections import Counter
from rebuild import GEN,OUT,SCORES,clock
from audit import read
clock('score audit start');a=read(GEN/'full.jsonl');scores=[json.loads(s) for s in SCORES.open()];key=lambda x:(x['id'],x['trial'],x['control']);d={key(x):x for x in scores};assert len(d)==384
issues=[]
for x in a:
 y=d[key(x)];hits=Counter(r[3] for r in x['opportunities'] if r[5]);op=Counter(r[3] for r in x['opportunities']);e=sum(x['early'].values())/x['S2'] if x['S2'] else None
 for field,v,old in [('S2',x['S2'],y['S2']),('E8',e,y['E8']),('lag_counts',[hits[i] for i in range(1,33)],y['lag_counts'][:32]),('opportunities',[op[i] for i in range(1,33)],y['opportunities'][:32])]:
  if v!=old:issues.append([key(x),field,v,old])
out={'packets':len(a),'fields':['S2','E8','first 32 lag_counts','first 32 opportunity counts'],'differences':issues}
(OUT/'SCORE_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');clock('score audit checkpoint');print(json.dumps(out)[:1500])
