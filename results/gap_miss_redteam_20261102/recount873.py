print('STEP873 INDEPENDENT RECOUNT',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from independent873 import decode,recount_all
from study873 import ownrows,jsonlines
def run(stage):
 clock(stage+'_recount_before');rows=ownrows(stage);by={r['trial']:r for r in rows};selected={r['trial'] for lang in ['en','fi'] for r in [z for z in rows if z['language']==lang][:8]};corners={r['trial'] for r in rows if r['CMm5']};selected|=corners;done=[]
 for part in range(2):
  for p in jsonlines(G/stage/f'packets{part}.jsonl'):
   if p['trial'] not in selected:continue
   r=by[p['trial']];assert decode(p['ct'],p['key'])==p['source']['pt'];z=recount_all(p['ct'])
   for k in z:
    if k=='windows':assert sorted(z[k])==sorted(r[k]),(p['trial'],k)
    else:assert json.loads(canon(z[k]))==json.loads(canon(r[k])),(p['trial'],k,z[k],r[k])
   done.append(dict(trial=p['trial'],language=r['language'],corner=r['CMm5'],independent_all_fields=True))
 assert {r['trial'] for r in done}==selected
 write(D/(stage.upper()+'_RECOUNT.json'),dict(n=len(done),balanced_minimum=16,corners=len(corners),all_corners=True,rows=done));clock(stage+'_recount_complete',n=len(done),corners=len(corners))
if __name__=='__main__':run(sys.argv[1])
