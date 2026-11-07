"""Only the requested fallback: finish fixed menu survivors, then A30 gate."""
from tc1177_common import *
from tc1177_run import child
from tc1177_checkpoint import checkpoint
from tc1177_menu_continue import main as continuation
from tc1177_ladder import gate

def main():
 clock('stageF_before');continuation();checkpoint('full A27 menu continuation disposition')
 unrun=read(R/'REQUEST_DRAFT_1177_MENU_READY.json')['remaining']
 if unrun:write(R/'A30_DISPOSITION1177.json',dict(status='UNRUN_TIME_LIMIT',reason='StageFpriority remains with A27UNRUNsurvivors; no full600second survivor cap plus delivery reserve fits.'));return
 room=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if room<1500:write(R/'A30_DISPOSITION1177.json',dict(status='UNRUN_TIME_LIMIT',reason='Insufficient time for A30control300second cap and source/gate startup before closeout.',remaining_seconds=room));return
 write(R/'RESERVATIONS30_1177.json',dict(plant_seeds=list(range(1177420000,1177420004)),null_seeds=list(range(1177470000,1177470004)),books=[b['book']for b in read(R/'SOURCES1177.json')['books'][4:8]],ABC='abcdefghijklmnopqrstuvwxyzåäö ',source_prior='English public books mapped into A30; no Finnish-prior power claim',gate='C12,91supplied opening cells; conservative relative to108literal menu cells',controls=[1177220000,1177220001,1177220002]))
 ok=False
 for cap in (300,900):
  if(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+800:break
  m=child('scripts/tc1177_control30.py',[],f'control30_{cap}',cap)
  if m['reason']=='EXIT':ok=True;break
  if m['reason']not in('TIME','MEMORY'):raise RuntimeError('A30FAILED_CONTROL '+str(m))
 if not ok:write(R/'A30_DISPOSITION1177.json',dict(status='CONTROL_CAPPED',reason='Exact conformance did not finish under available declared caps'));return
 result=gate('C12',alphabet=30,engine='named30');write(R/'A30_DISPOSITION1177.json',dict(status=result['status'],correct=result['correct'],Eye_calls=0,reason='StageFrequested A30menu-port gate only. An A30Eye menu requires its own concrete freeze after a passed gate; no A30Eye call has been made.'))
 clock('stageF_complete',A30=result['status']);checkpoint('A30 menu port fresh gate')
 if result['status']=='PASS'and(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>1800:
  from tc1177_menu30 import main as menu30
  menu30()
if __name__=='__main__':main()
