"""Replay frozen experimental groups serially; no new seeds or overwrites."""
from common import *
import stats,prepare

def main():
 p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x,x['path']
 for stage in ['pilot','screen','confirm']:
  receipt=read(stage.upper()+'.json')
  if receipt['status']!='COMPLETE':continue
  ids=p['allocation'][stage]['trials'];tag='reproduction_'+stage;src=GEN/(tag+'_jobs.json');dst=GEN/(tag+'_packets.jsonl');src.write_text(json.dumps([dict(trial=t,stage=stage,control=False) for t in ids])+'\n')
  with (GEN/(tag+'.log')).open('x') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),'draw',str(src),str(dst),str(time.time()+2400)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=2400)
  assert dst.read_bytes()==(GEN/(stage+'_packets.jsonl')).read_bytes();C=card();ss=[]
  for q in rows(dst):
   assert [__import__('physical').physical(q['key'],b)['out'] for b in q['S']]==q['pt'];ss.append(stats.score(q,C))
  assert clean(ss)==clean(rows(GEN/(stage+'_scores.jsonl')))
  print(stage,receipt['trials'],'groups: all packet/score fields exact',flush=True)
if __name__=='__main__':main()
