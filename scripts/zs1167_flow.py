"""Sequential remaining stages; invokes no second numerical worker.

Start only after the Stage2foreground command has exited and pushed. Exact
model settings are already frozen. The only public Eye import is inside the
separately pushed Stage4FREEZE1167 implementation.
"""
from zs1167_common import *
def main():
 clock('remaining_flow_before');assert (R/'LADDER1167.json').exists();assert not (R/'FLOW1167.json').exists();flow=dict(status='RUNNING',completed=[],current=None);write(R/'FLOW1167.json',flow)
 for label,script,args in [('full_crib_controls','scripts/zs1167_fullcrib.py',[]),('complete_unrun_synthetic_calls','scripts/zs1167_finish_ladder.py',[]),('owner_gate','scripts/zs1167_gate.py',[]),('frozen_Eye_campaign','scripts/zs1167_eye.py',[])]:
  clock('flow_stage_before',label=label);flow['current']=label;write(R/'FLOW1167.json',flow);subprocess.run([PY,script,*args],check=True);flow['completed'].append(label);write(R/'FLOW1167.json',flow)
 for label,script,args in [('reproduce_synthetic_bytes','scripts/zs1167_reproduce.py',['--output','generated/zs1167/reproduced_final']),('replay_synthetic_keys','scripts/zs1167_close.py',['replay'])]:
  clock('flow_stage_before',label=label);flow['current']=label;write(R/'FLOW1167.json',flow);mon=child(script,args,120,label)
  if mon['reason'] in ('TIME','MEMORY'):
   retryargs=args if label!='reproduce_synthetic_bytes' else ['--output','generated/zs1167/reproduced_final_retry'];mon=child(script,retryargs,600,label+'_rerun')
  assert mon['reason']=='EXIT',(label,mon);flow['completed'].append(label);write(R/'FLOW1167.json',flow)
 flow['current']='final_report_ledger_map_and_delivery';write(R/'FLOW1167.json',flow);subprocess.run([PY,'scripts/zs1167_close.py','document'],check=True);flow['completed'].append(flow['current']);flow['current']=None;flow['status']='COMPLETE';flow['end_utc']=dt.datetime.now(dt.timezone.utc).isoformat();flow['awake_seconds']=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();write(R/'FLOW1167.json',flow);clock('remaining_flow_complete');checkpoint('final stage receipts and sequential flow completion')
if __name__=='__main__':main()
