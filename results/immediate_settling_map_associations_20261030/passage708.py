import json,pathlib,collections
import numpy as np
D=pathlib.Path(__file__).resolve().parent
rows=[json.loads(s) for s in open(D/'generated/own_rows.jsonl')]
def summary(v):return [float(x) for x in np.quantile(v,[0,.25,.5,.75,1])] if v else None
out={}
for r in rows:
 for scope in ('all',r['language'],str(r['book'])):
  out.setdefault(r['id'],{}).setdefault(scope,[]).append(r)
for role in out:
 for scope,rs in list(out[role].items()):out[role][scope]={'n':len(rs),'passage_support':summary([r['passage_support'] for r in rs]),'max_length':summary([r['max_length'] for r in rs])}
(D/'PASSAGE_SUMMARIES.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
