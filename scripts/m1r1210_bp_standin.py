"""Synthetic lifecycle call, deliberately no Eye or puzzle-input imports."""
import json,os,sys,time
from pathlib import Path
x=json.loads(Path(sys.argv[1]).read_text());out=Path(sys.argv[2]);time.sleep(x.get('sleep',2))
with Path(x['launches']).open('a')as f:f.write(json.dumps(dict(tag=x['tag'],pid=os.getpid()))+'\n')
tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(dict(status=x.get('status','SAT'),seconds=x.get('sleep',2),standin=True))+'\n');os.replace(tmp,out)
