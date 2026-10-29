import sys,json
from pathlib import Path
import run,pipeline
O=Path(__file__).resolve().parent;G=O/'generated'
name=sys.argv[1]
if not name.isidentifier():raise ValueError('new tag must be identifier')
dest=G/name;dest.mkdir(exist_ok=False);advanced=json.loads((O/'MAIN_SEAL.json').read_text())['advanced'];main=json.loads((O/'MAIN.json').read_text());result={}
for label,start,n,families in [('pilot',341010000,12,run.FAMS),('main',341100000,32,advanced)]:
 for fam in families:
  tag=label+'_'+fam;rows,seal=run.stage(fam,start,n,tag,dest)
  assert all(run.sha(dest/(tag+x))==run.sha(G/(tag+x)) for x in ('_raw.jsonl','_closed.jsonl'))
  if label=='main':assert pipeline.canon(run.aggregate(rows))==pipeline.canon(main[fam]['cells']) and pipeline.signs(rows)==main[fam]['signs']
  result[tag]='identical'
run.dump(dest/'validation.json',result)
