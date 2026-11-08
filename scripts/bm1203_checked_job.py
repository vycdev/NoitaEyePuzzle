"""Draft launch guard: a resumed Eye phase also requires a published freeze.

The frozen scientific job/engine stay byte-identical. This wrapper strengthens
only git publication and resume checks before its already-gated Eye method.
"""
from bm1203_job import *
_original_eye=Job.eye
_original_synthetic=Job.synthetic

def published(path):
 relative=str(path.relative_to(ROOT));r=subprocess.run(['git','show','origin/main:'+relative],capture_output=True)
 return r.returncode==0 and hashlib.sha256(r.stdout).hexdigest()==pin(path)['sha256']

def checked_eye(self,cfg):
 name=cfg['name'];assert self.s['designs'][name]['gate']['status']=='PASS'
 frozen=R/f'FREEZE1203_{name}.json'
 if not frozen.exists():
  dump('FREEZE1203_'+name,dict(design=name,gate=pin(self.p/f'gate_{name}_RESULT.json'),decoder=pin(self.a.freeze),one_Eye_R_call=True,Eye_cap=3600,parent_cap=3600,parents=4,Eye_bytes_not_yet_opened=True,utc=utc()))
  dump('FREEZE1203',dict(designs=[pin(q)for q in sorted(R.glob('FREEZE1203_M1_*.json'))],rule='FreshPASS and pushedfreeze before each design Eyeimport'))
 checkpoint('FREEZE1203 '+name+' published-check before single Eye R decode')
 # checkpoint normally commits and pushes. If an interrupted attempt committed
 # locally but failed at push, its no-diff fast path is insufficient on resume.
 for _ in range(12):
  if published(frozen):break
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode!=0:
   subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 else:raise RuntimeError('Pushed FREEZE1203 not verified; Eye bytes remain closed')
 assert published(frozen),'FREEZE1203 publication required on every resume'
 result=_original_eye(self,cfg)
 if result is not None:
  dump('EYE_FOLLOWUP1203_'+name,result|dict(design=name,counting_horizon=cfg['counting_horizon'],fresh_gate=pin(self.p/f'gate_{name}_RESULT.json')))
  selected=result['rows'][0]
  note=ROOT/'notes/BASEMEM_20261108.md';marker='<!-- BASEMEM1203_FOLLOWUP_'+name+' -->'
  if note.exists()and marker not in note.read_text():
   text=note.read_text()+'\n\n'+marker+'\n\nPost-job followup '+name+': Eye '+selected['status']+', counting horizon '+str(cfg['counting_horizon'])+'; '+str(selected.get('seconds'))+' seconds. Report-only A27v3 readable='+str(selected['readable'])+'.\n'
   if selected['status']=='SAT':
    text+='\nSelected full legal plaintext, independently physically re-encrypted in all nine bodies:\n\n```text\n'+'\n'.join(selected['plaintext'])+'\n```\n'
   note.write_text(text)
  checkpoint('BASEMEM1203 gated followup '+name+' Eye '+selected['status'])
 return result

def checked_synthetic(self,cfg,phase):
 result=_original_synthetic(self,cfg,phase)
 if phase=='gate'and result is not None:
  name=cfg['name'];faults=[]
  for i in range(4):
   tag=f'gate_{name}_{i}_null';row=self.s['completed'][tag];reason=row['seal'].get('resource_reason','LOST_WATCHDOG')
   if reason not in ('EXIT','TIME','MEMORY'):
    faults.append(dict(tag=tag,reason=reason));result['null_grades'][i].update(success=False,uncertified_resource_failure=reason)
  if faults:result.update(status='FAIL',owner_gate_credit=False,resource_failures=faults)
  result['marginal']=result['status']=='PASS'and result['plant_successes']==3
  write(self.p/f'gate_{name}_RESULT.json',result)
  dump('OWNER_GATE_FOLLOWUP1203_'+name,result|dict(design=name,readability_report_only=True))
 return result

Job.synthetic=checked_synthetic

Job.eye=checked_eye
if __name__=='__main__':
 if '--smoke'not in sys.argv:
  req=read(R/'REQUEST_DRAFT_1203.json');assert pin(Path(__file__))==req['launch_guard'];assert pin(R/'DECODER_FREEZE1203.json')==req['freeze']
 main()
