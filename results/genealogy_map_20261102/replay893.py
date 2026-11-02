"""Replay balanced saved source/null pairs and preserve historical input pins."""
import hashlib,json,pathlib
from run893 import P,G,clock,write,r,g
def run():
 clock('seed_replay_before');main=json.loads((P/'MAIN_TABLES.json').read_text());books=r.Books();out=[]
 for key,spec in main['selected'].items():
  source=key.split(':')[1];law=spec['law'];mu=spec['mu'];mu=tuple(mu) if isinstance(mu,list) else mu
  base=main['files'][key].replace(':','__');nullbase=main['files'][key+'_NULL'].replace(':','__')
  originals=[json.loads(s) for s in (G/'r1|confirmation'/(base+'.jsonl')).open()][:16]
  nulls=[json.loads(s) for s in (G/'r1|confirmation'/(nullbase+'.jsonl')).open()][:16]
  for i in range(16):
   p=g.generate(source,law,mu,i,'r1|confirmation',books);n=g.null(p,'r1|confirmation')
   okay=p['texts']==originals[i]['source']['texts'] and p['tree']==originals[i]['source']['tree'] and p['proposals']==originals[i]['source']['proposals'] and n['texts']==nulls[i]['source']['texts']
   assert okay,(key,i)
   out.append(dict(cell=key,index=i,language=p['language'],source_and_null_match=okay))
 inputs=json.loads((P/'INPUTS.json').read_text())['inputs'];unchanged=[]
 for item in inputs:
  q=pathlib.Path(item['path']);okay=hashlib.sha256(q.read_bytes()).hexdigest()==item['sha256'];assert okay,item['path'];unchanged.append(dict(path=item['path'],unchanged=okay))
 write('SEED_REPLAY.json',dict(status='PASS',balanced_source_null_pairs=len(out),rows=out,historical_and_public_input_pins=unchanged));clock('seed_replay_complete',source_null_pairs=len(out))
if __name__=='__main__':run()
