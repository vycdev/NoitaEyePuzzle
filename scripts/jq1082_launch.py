"""Storage-only launch configuration of unchanged, SHA-pinned puzzle runners."""
from jq1082_common import *
import argparse, shutil
def compact_controls(rows,out):
 records=[]
 for i,x in enumerate(rows):
  records.append(dict(source_name=x['source_name'],status=x['status'],exhaustive=x['exhaustive'],hits=x['hits'],wall_seconds=x['wall_seconds'],comparisons=x['replay_comparison'],all_nine_reencrypted=all(h['reencrypted_all_nine']for h in x['emitted']),characters=sum(h['characters']for h in x['emitted']),output_sha256=x['output_sha256'],semantic_output_sha256=x['semantic_output_sha256'],bulk_receipt=pin(out/'calls'/f'{i:06d}.json')))
 write(R/'CONTROLS1082.json',dict(status='PASS',canonical_exact_recoveries=2,characters_reencrypted=2054,rows=records,recovery_gate_credit=0))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['09','controls','1021']);ap.add_argument('--future',action='store_true');a=ap.parse_args()
 assert not a.future or a.stage=='1021'
 def stamp(label):
  if a.future:
   print(canon(dict(stage=label,utc=dt.datetime.now(dt.timezone.utc).isoformat(),future_resume=True)),flush=True)
  else:clock(label)
 p=read(R/'PINS1082.json');assert (R/'RESERVATIONS1082.json').exists()
 if a.future:
  req=read(R/'REQUEST_DRAFT_1021_RESUME1082_READY.json')
  for path,h in req['hashes'].items():assert sha(ROOT/path)==h,('FUTURE_RESUME_PIN',path)
  for x in read(ROOT/req['continuation_manifest']['path'])['files']:
   assert sha(ROOT/x['path'])==x['sha256']and(ROOT/x['path']).stat().st_size==x['bytes']
 key='09'if a.stage=='09'else'1021';assert p['groups'][key]['status']=='PASS'
 stamp('stage1_before'if key=='09'else'stage2_'+a.stage+'_before')
 if not a.future:status(a.stage+'_before')
 if a.stage=='09':
  import tp1078_resume09 as m
  # Only G is configured: exact copied seal/input satisfy the frozen checks.
  m.G=G/'compat1078'
  for src,dst in [(ROOT/'generated/tp1078/eye09/SEAL.json',m.G/'eye09/SEAL.json'),(ROOT/'generated/tp1078/inputs/EYE_INPUT1078.json',m.G/'inputs/EYE_INPUT1078.json')]:
   dst.parent.mkdir(parents=True,exist_ok=True)
   if dst.exists():assert sha(dst)==sha(src)
   else:shutil.copyfile(src,dst)
  assert read(m.G/'inputs/EYE_INPUT1078.json')['ciphertext']==read(OLD/'generated/EYE_INPUT.json')['ciphertext']
  seconds=3600-clock('stage1_launch')-5;assert seconds>0
  sys.argv=['tp1078_resume09.py','--begin','3690266624','--end','4294967296','--seconds',str(seconds),'--out',str((m.G/'suffix1082').relative_to(ROOT))]
 else:
  import jq1056_runner as m
  m.BASE=G/'production1021';m.CONTROL_BASE=G/'controls1021'
  if a.stage=='controls':
   spec=read(ROOT/'results/jobqueue_1056_20261105/generated/controls/REPLAY_LIST.json')
   grades=read(ROOT/'results/whole_message_1021_20261104/GATE_RESULT1021.json')['grades']
   exact={f'GATE_p{x["i"]}_plant'for x in grades if x['certificate']['status']=='EXACT'and x['certificate']['correct']==1027}
   spec['calls']=[x for x in spec['calls']if x['source_name']in exact][:2];assert len(spec['calls'])==2
   write(G/'CONTROL_LIST1082.json',spec)
   sys.argv=['jq1056_runner.py','--replay-list',str(G/'CONTROL_LIST1082.json'),'--workdir',str(m.CONTROL_BASE/'replay')]
  else:
   c=read(R/'CONTROLS1082.json');assert c['status']=='PASS'
   sys.argv=['jq1056_runner.py','--resume','--workdir',str(m.BASE)]
 for k in ['TMPDIR','TMP','TEMP']:os.environ[k]=str(G/'tmp')
 os.environ['XDG_CACHE_HOME']=str(G/'cache')
 if not a.future:os.environ['LONGJOB_WORKERS']='1'
 workers=int(os.environ.get('LONGJOB_WORKERS','1'));assert workers in [1,2]
 if not a.future:write(R/('STORAGE_ADAPTER_'+a.stage+'1082.json'),dict(source=pin(ROOT/('scripts/tp1078_resume09.py'if a.stage=='09'else'scripts/jq1056_runner.py')),source_unchanged=True,configured_paths=dict(G=str(m.G))if a.stage=='09'else dict(BASE=str(m.BASE),CONTROL_BASE=str(m.CONTROL_BASE)),numerical_settings_changed=False,workers=workers,argv=sys.argv))
 m.main()
 if a.stage=='09':
  out=m.G/'suffix1082';z=read(out/'eye.json');fin=read(out/'FINISH.json');prev=read(TP/'EYE1078_M69-09.json')
  write(R/'EYE1082_M69-09.json',dict(**fin,previous_range=prev['combined_range'],combined_range=[0,fin['covered_range'][1]],new_seeds=sum(x['seed_count']for x in z['rows']),legal_keys=z['hits'],chunks=len(z['rows']),native_seconds=sum(x['seconds']for x in z['rows']),output=pin(out/'eye.json'),seal=pin(out/'SEAL.json'),nulls=pin(TP/'NULLS1078.json'),no_overlap=True))
 elif a.stage=='controls':
  out=m.CONTROL_BASE/'replay';result=read(out/'RESULT.json');rows=[read(x)for x in sorted((out/'calls').glob('*.json'))]
  assert result['status']=='REPLAY_COMPLETE'and result['done']==2
  for x in rows:
   assert x['hits']==1 and all(x['replay_comparison'][k]for k in ['status_match','exhaustive_match','keys_and_text_match','semantic_output_hash_match'])
   assert all(h['reencrypted_all_nine']and h['characters']==1027 for h in x['emitted'])
  compact_controls(rows,out)
 stamp(a.stage+'_checkpoint')
 if not a.future:status(a.stage+'_checkpoint')
if __name__=='__main__':main()
