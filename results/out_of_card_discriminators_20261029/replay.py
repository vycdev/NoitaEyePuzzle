"""Non-destructive synthetic replay. Never calls or reads the Eye finalizer branch."""
from study import *
from freeze import make_tables
from evaluate import finalize_file
from counters import NAMES

def main(tag):
 assert tag and all(c.isalnum() or c in '_-' for c in tag)
 target=G/('replay_'+tag);target.mkdir(exist_ok=False);(target/'tmp').mkdir();(target/'cache').mkdir()
 start=time.monotonic();verify_inputs();out=[]
 for r in load('RUNTIME_CLOSURE_SUPPLEMENT.json')['stages']:assert pin(r['lazy_dependency']['path'])==r['lazy_dependency']
 for stage,base,n,which in [('pilot',312000000,16,ALL),('reference',312100000,64,load('PILOT.json')['qualifying'])]:
  assert time.monotonic()-start<14400
  src=target/(stage+'_jobs.json');dst=target/(stage+'_packets.jsonl');jobs=[dict(stage=stage,id=a,trial=t,which=which) for t in balanced(base,n) for a in ARMS];src.write_text(json.dumps(jobs))
  e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(target/'tmp'),XDG_CACHE_HOME=str(target/'cache'),EDIT_NAMESPACE='271000000')
  with (target/(stage+'.log')).open('x') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),str(src),str(dst),str(time.time()+14400-(time.monotonic()-start))],env=e,stdout=log,stderr=log,check=True,timeout=14400-(time.monotonic()-start))
  expected=load(stage.upper()+'_CLOSED.json')['packets'];actual=pin(dst);assert actual['sha256']==expected['sha256'] and actual['bytes']==expected['bytes']
  data,checks=validate(dst,which,True);assert data==load(stage.upper()+'_SCORES.json') and checks==load(stage.upper()+'_VALIDATION.json')
  if stage=='reference':
   assert make_tables(data,which)==load('REFERENCE_TABLES.json')
   dropped={str(i):[] for i in range(9)}
   for q in rows(dst):
    for i in range(9):dropped[str(i)].append(dict(id=q['id'],trial=q['trial'],values=measure(q['S'],which,drop=i)['values']))
   assert {i:make_tables(v,which) for i,v in dropped.items()}==load('LOMO_REFERENCE_TABLES.json')
  out.append(dict(stage=stage,packets=actual,validation=checks,byte_identical=True))
 stand=next(rows(target/'pilot_packets.jsonl'));raw={'messages':{n:{'values':[0]+s} for n,s in zip(NAMES,stand['S'])}}
 (target/'standin.json').write_text(json.dumps(raw));r=finalize_file(target/'standin.json',O/'REFERENCE_TABLES.json',O/'LOMO_REFERENCE_TABLES.json')
 assert r==json.loads((G/'synthetic_standin_result.json').read_text())
 receipt=dict(pass_=True,synthetic_only=True,Eye_reads=0,stages=out,standin_finalizer_exact=True,LOMO_reference_tables_exact=True,elapsed_seconds=time.monotonic()-start,utc=dt.datetime.now(dt.timezone.utc).isoformat())
 (target/'REPLAY.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if __name__=='__main__':main(sys.argv[1])
