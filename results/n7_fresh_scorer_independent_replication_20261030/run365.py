"""Freeze preflight, one pilot, then conditional main; never retry a search."""
import json,subprocess,time,traceback
from pathlib import Path
from common import ROOT,REPO,clock,digest,save
from runner365 import stage,read

def run():
 clock('freeze_before')
 assert read('BARRIER.json')['status']=='PASS'
 assert read('SUPPLIED_REHEARSAL_DECISION.json')['summary']['plant_success']==1
 assert read('SUPPLIED_REHEARSAL_REPORT.json')['seed_replay']
 auth=read('../ciphertext_only_n7_redteam_completion_20261029/AUTHENTICATION.json')
 byname={Path(x['path']).name:x for x in auth['files']}
 deps=sorted((ROOT/'dependencies').iterdir())
 for f in deps:
  item=byname[f.name]
  assert digest(f)==item['sha256']
  historical=subprocess.run(['git','show','d7af46f5:'+item['path']],cwd=REPO,capture_output=True,check=True).stdout
  import hashlib
  assert hashlib.sha256(historical).hexdigest()==item['sha256']
 original=(ROOT/'dependencies/solver270.py').read_text()
 assert (ROOT/'solver365.py').read_text()==original.replace('from source_probability import probability','from scorer365 import likelihood as probability')
 scientific=['common.py','scorer365.py','physical365.py','tc365.py','aggregate365.py','validate365.py','runner365.py','run365.py','solver365.py']
 files=[ROOT/x for x in scientific]+deps
 save('FREEZE.json',{'files':{str(f.relative_to(ROOT)):digest(f) for f in files},'inputs':'model 142, N7 m1 anonymous A3 scale4, nine bodies 468 characters','solver_seeds':{'pilot':[270600000,270600001],'main':list(range(270600000,270600008))},'plant_tags':[365100000,365100001,365100002,365100003],'null_tags':[365200000,365200001,365200002,365200003],'pilot_plant':[365010000],'pilot_null':[365010001],'native_seconds':60,'whole_worker_seconds':180,'selection':'270 rational positive-source 98% ball center, lexicographic ties, complete legal exact fit','null':'first seven cells per body copied, independent uniform nonprevious-label remainder, no redraw','rule':'pilot >=98% and both exact witnesses, null unaccepted; main >=3/4 >=98% and both exact witnesses, 0/4 null accepted','forecast':'twice pilot pair elapsed times four, plus 1200 seconds delivery reserve','isolation':'dataflow only; search, generator, enumerator shared; historical likelihood was viewed before independent implementation','checkpoint':clock('freeze_complete')})
 start=time.monotonic();passed=stage('PILOT',[365010000],[365010001],[270600000,270600001]);elapsed=time.monotonic()-start
 remaining=clock('pilot_forecast')['remaining_seconds'];forecast=8*elapsed+1200
 save('PILOT_FORECAST.json',{'pilot_pass':passed,'elapsed_pair_seconds':elapsed,'twice_measured_four_pair_seconds':8*elapsed,'delivery_reserve_seconds':1200,'forecast_seconds':forecast,'remaining_seconds':remaining,'main_authorized':passed and forecast<remaining})
 if not passed or forecast>=remaining:return
 stage('MAIN',list(range(365100000,365100004)),list(range(365200000,365200004)),list(range(270600000,270600008)))
if __name__=='__main__':
 try:run()
 except Exception as e:
  save('FAILED_STAGE.json',{'error':repr(e),'traceback':traceback.format_exc(),'checkpoint':clock('failure')});raise
