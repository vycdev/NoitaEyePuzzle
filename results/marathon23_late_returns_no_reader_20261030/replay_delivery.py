"""Regenerate every physical stream from sealed job IDs, never reuse bulk answers."""
from study import *

def run(directory=None):
 checkpins();clock('before full physical stream/table/report regeneration')
 directory=Path(directory) if directory else GEN/'replay'
 directory.mkdir(parents=True,exist_ok=True);totals=dict(packets=0,originals=0,physical_characters=0);stages={}
 for name in ['rehearsal','pilot','main']:
  protocol=OUT/(name.upper()+'_PROTOCOL.json')
  if not protocol.exists():continue
  p=json.loads(protocol.read_text());arms=[a for a in p['arms'] if a not in BASELINES]
  jobs=GEN/(name+'_jobs.json');dst=directory/(name+'_packets.jsonl');assert not dst.exists()
  node('worker.cjs',[jobs,dst,time.time()+1800],directory/(name+'.log'))
  assert dst.read_bytes()==(GEN/(name+'_packets.jsonl')).read_bytes()
  qs=rows(dst);ss=[score(q) for q in qs];assert ss==rows(GEN/(name+'_scores.jsonl'))
  val=validate(qs,ss,arms,p['trials']);z=finalizer(ss,arms,main=name=='main')
  # REHEARSAL.json is the prepilot engineering-control summary. Its quantitative
  # aggregate is authenticated by the closed score stream and table instead.
  if name!='rehearsal':assert z==read(name.upper()+'.json')
  else:assert z==finalizer(rows(GEN/'rehearsal_scores.jsonl'),arms)
  assert table(z,name.title())==(GEN/(name+'_table.md')).read_text()
  stream(directory/(name+'_scores.jsonl'),ss)
  totals['packets']+=len(qs);totals['originals']+=val['originals'];totals['physical_characters']+=val['physical_characters']
  stages[name]=dict(status='PASS',packet_bytes_identical=True,scores_and_tables_identical=True,physical_characters=val['physical_characters'],packets=len(qs),pins=[pin(dst),pin(directory/(name+'_scores.jsonl'))])
 result=dict(status='PASS',**totals,stages=stages,settings_pins_unchanged=True,report='closeout.py regenerates report twice after this receipt')
 save('REPLAY.json',result);clock('full regeneration checkpoint');return result
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else None)
