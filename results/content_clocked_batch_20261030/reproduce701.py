"""Regenerate frozen groups with a fresh execution clock; original files preserved."""
from analysis701 import *
from format701 import canonical_markdown
import shutil

def main():
 begin=time.monotonic();end=time.time()+14400-1200;dest=G/'reproduce'
 dest.mkdir(exist_ok=False)
 for b in load(D/'INPUTS.json')['books']:
  q=ROOT/b['copy']['path']
  if not q.exists():
   rel=pathlib.Path(str(q).split('/generated/public/')[1]);choices=[ROOT/rel,pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/rel]
   p=next(p for p in choices if p.exists());q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
  assert pin(q)==b['copy']
 allocation=load(D/'ALLOCATION.json')
 for stage,base,arms,n,nn,rn in [('physical',701050000,ARMS,2,2,2),('pilot',701100000,ARMS,256,64,256),('main',701200000,allocation['kept'],allocation['n'],allocation['null_n'],allocation['reference_n'])]:
  assert time.time()<end;g=dest/stage;g.mkdir();trials=balanced(base,n)
  save('source_jobs.json',[dict(trial=t,stage=stage) for t in trials],g)
  node('source701.cjs',g/'source_jobs.json',g/'source_rows.jsonl',timeout=end-time.time())
  source={r['trial']:r for r in rows(g/'source_rows.jsonl')};jobs=[]
  for i,t in enumerate(trials):
   for a in ['K0',*arms]:jobs.append(dict(id=a,trial=t,stage=stage,null=i<nn,A=source[t]['A'].get(a,{}),source_hash=source[t]['source_hash']))
   if i<rn:jobs.append(dict(id='R_6_3',trial=t,stage=stage,null=False,source_hash=source[t]['source_hash']))
  save('jobs.json',jobs,g);node('worker701.cjs',g/'jobs.json',g/'packets.jsonl',end,timeout=end-time.time())
  rs=[]
  with (g/'rows.jsonl').open('w') as f:
   for p in rows(g/'packets.jsonl'):
    r=score(p);rs.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
  status='DESCRIPTIVE_ONLY' if stage=='main' and allocation['descriptive_only'] else None
  prefix={'physical':'CONTROL_','pilot':'PILOT_','main':'MAIN_'}[stage]
  write_tables(rs,arms,base=g,prefix=prefix,status=status,kills={} if stage=='main' else None)
  canonical_markdown(g/(prefix+'EXTENDED.md'))
  for p in g.glob(prefix+'*'):
   old=(G/'writer_rehearsal' if stage=='physical' else D)/p.name
   if not old.exists():continue
   assert load(p)==load(old) if p.suffix=='.json' else p.read_bytes()==old.read_bytes(),p
  print('reproduced',stage,len(rs),'packets',flush=True)
 save('REPRODUCTION.json',dict(status='PASS',elapsed_seconds=time.monotonic()-begin,cohorts=['physical','pilot','main'],fresh_execution_clock=True,frozen_namespace_and_scientific_parameters=True),dest)

if __name__=='__main__':main()
