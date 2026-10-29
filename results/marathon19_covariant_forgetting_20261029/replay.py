"""Clean regeneration without touching historical packets or seals."""
from common import *
import run
from baseline import scores,cells
def main(tag):
 assert tag.replace('_','').isalnum()
 clock('Replay before clean full packet regeneration');run.checkpins();receipts=[]
 for name in ['confound','screen','calibration','pilot']:
  path=GEN/(name+'_jobs.json')
  if not path.exists():continue
  qs=node(json.loads(path.read_text()),tag+'_'+name);p=GEN/(tag+'_'+name+'_packets.jsonl');original=GEN/(name+'_packets.jsonl');assert pin(p)['sha256']==pin(original)['sha256']
  ss=scores(qs);assert clean(ss)==rows(GEN/(name+'_scores.jsonl'))
  if name!='confound':
   proto=read(name.upper()+'_PROTOCOL.json');main_scores=[s for s in ss if not s['control']];result=dict(status='PASS',cells=cells(main_scores))
   if name!='calibration':result.update(run.decision(result['cells'],main_scores,proto['arms'],proto['n'],name=='pilot'))
   assert clean(result)==read(name.upper()+'.json')
  receipts.append(dict(stage=name,packets=len(qs),sha256=pin(p)['sha256'],scores_exact=True,summary_exact=True));clock('Replay '+name+' checkpoint')
 save(tag.upper()+'_REPLAY.json',dict(status='PASS',stages=receipts,packets=sum(x['packets'] for x in receipts)));run.checkpins()
if __name__=='__main__':main(sys.argv[1])
