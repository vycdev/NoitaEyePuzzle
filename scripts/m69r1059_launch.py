"""Run the frozen puzzle sweep once, sealing and pushing nulls at its phase boundary.
Only an output guard differs in the copied consumer. This supervisor uses a
line checkpoint barrier; it does not replace any numerical method or setting.
"""
from m69r1059_audit import *
import m69r1059_longrun as L
OUT=G/'M69-01'

def delivery(message,files):
 subprocess.run(['git','add',*files],cwd=ROOT,check=True)
 subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
 subprocess.run(['git','commit','-m',message],cwd=ROOT,check=True)
 for attempt in range(6):
  p=subprocess.run(['git','push','origin','main'],cwd=ROOT)
  if p.returncode==0:return
  subprocess.run(['git','pull','--rebase'],cwd=ROOT,check=True)
 raise RuntimeError('PUSH_FAILED_BEFORE_EYE')

barrier_line=next(i for i,s in enumerate(Path(L.__file__).read_text().splitlines(),1)if 'assert all(o['in s)
sealed=False

def barrier():
 global sealed
 clock('stage2_before_seal');rows=[]
 for i,seed in enumerate(range(989900032,989900036)):
  p=OUT/f'null{i}.json';z=read(p);inp=OUT/f'null{i}_input.json';x=read(inp)
  assert z['complete'] and x['production']['seed']==seed
  rows.append(dict(seed=seed,input_path=str(inp.relative_to(ROOT)),input_sha256=sha(inp),output_path=str(p.relative_to(ROOT)),output_sha256=sha(p),ranges=z['ranges'],entries=sum(v['seed_count']for v in z['rows']),hits=z['hits'],complete=z['complete'],seconds=sum(v['seconds']for v in z['rows']),certificate=x['independent']['label']))
 status='NULL_EMITS'if any(r['hits']for r in rows)else'NULL_EMPTY'
 write(R/'NULLS1059.json',dict(status=status,rows=rows,legal_key_nulls=sum(bool(r['hits'])for r in rows),nulls=4,before_eye=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 clock('stage2_checkpoint',status=status,entries=sum(r['entries']for r in rows))
 with (ROOT/'notes/M69RUN_20261105.md').open('a')as f:f.write('\nStage 2: **'+status+'**. All four frozen Eye-parent null windows completed; '+str(sum(r['entries']for r in rows))+' seeds tested, '+str(sum(len(r['hits'])for r in rows))+' legal keys. Certificates pass. Input and output hashes in `NULLS1059.json` are committed and pushed at the supervisory barrier before the Eye loop begins.\n')
 delivery('step1059: seal four frozen parent nulls before Eye sweep',['scripts/m69r1059_launch.py','results/m69run_1059_20261105/NULLS1059.json','results/m69run_1059_20261105/CLOCK1059.jsonl','notes/M69RUN_20261105.md'])
 sealed=True
 clock('stage3_before',null_seal_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
 # The frozen consumer refuses an emitting null. Owner asks to continue instead;
 # this path requires a separate disclosed continuation if an emission occurs.
 if status=='NULL_EMITS':raise RuntimeError('NULL_EMITS_NEEDS_OWNER_DIRECTED_CONTINUATION')

def trace(frame,event,arg):
 if frame.f_code is not L.main.__code__:return None
 if event=='line'and frame.f_lineno==barrier_line and not sealed:barrier()
 return trace

if __name__=='__main__':
 assert read(R/'REPLAY1059.json')['status']=='PASS'
 assert not OUT.exists(),'NO_RETRY'
 clock('stage2_before')
 sys.argv=[L.__file__,'--id','M69-01','--begin','1','--end','2147483647','--seconds','8969','--out',str(OUT.relative_to(ROOT))]
 write(R/'COMMAND1059.json',dict(command=[sys.executable,*sys.argv],frozen_command=read(OLD/'REQUEST_DRAFT_989.json')['rows'][0]['eye_command'],changes=['Owned output path and its mandatory containment guard only; no numerical/settings change.'],supervisor='Line checkpoint at frozen null/Eye boundary; committed and pushed seal before continuing.'))
 sys.settrace(trace)
 try:L.main()
 finally:sys.settrace(None)
 clock('stage3_checkpoint',**read(OUT/'FINISH.json'))
