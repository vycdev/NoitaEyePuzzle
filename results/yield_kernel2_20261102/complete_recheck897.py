"""Complete32 literal history checks when the pilot power stop leaves one cell."""
from runtime897 import *
from features897 import census
import recount897 as RC

def run():
 checkpoint('history32_completion_before')
 original=read(D/'RECHECK.json');write(G/'recheck_before_history32_completion.json',original)
 rows=[]
 for line in (G/'control_packets.jsonl').open():
  if len(rows)>=32:break
  p=json.loads(line);x,b=RC.independent(p['pt'],p['S'],TREE)
  assert x==census(p['pt'],TREE).tolist()
  assert digest(x)==p['forecast']['census_hash'] and b==p['row']['bins']
  rows.append(dict(packet_id=p['packet_id'],language=p['language'],census_sha=digest(x)))
 assert len(rows)==32 and collections.Counter(r['language']for r in rows)==dict(en=16,fi=16)
 proof=dict(passed=True,n=32,languages=dict(en=16,fi=16),rows=rows,reason='power stop leaves one encrypted control cell; complete the required32-census check without new encryption')
 write(D/'HISTORY_RECHECK.json',proof);original['history_packets']=32;original['history_completion']=dict(file='HISTORY_RECHECK.json',sha256=sha(D/'HISTORY_RECHECK.json'),original_receipt='generated/recheck_before_history32_completion.json')
 write(D/'RECHECK.json',original)
 e=read(D/'ENVIRONMENT.json')
 e['clang']=subprocess.check_output(['clang++','--version'],text=True).strip();e['node']=subprocess.check_output(['node','--version'],text=True).strip()
 write(D/'ENVIRONMENT.json',e)
 checkpoint('history32_completion_complete',packets=32,languages=proof['languages'])
if __name__=='__main__':run()
