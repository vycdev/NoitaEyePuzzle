"""Pre-plant fixed-naming successor-SAT completion calibration."""
from zs1167_run import *
def main():
 clock('stage1_sat_before');mon=child('scripts/zs1167_sat_controls.py',[],120,'sat_controls')
 if mon['reason'] in ('TIME','MEMORY'):mon=child('scripts/zs1167_sat_controls.py',[],600,'sat_controls_rerun')
 if mon['reason']!='EXIT':
  write(R/'SAT_DISPOSITION1167.json',dict(status='CAPPED' if mon['reason'] in ('TIME','MEMORY') else 'IMPLEMENTATION_ERROR',monitor=mon,selected_for_fresh_ladder=False));return
 assert read(R/'SAT_CONTROLS1167.json')['status']=='PASS'
 truth=read(ROOT/'generated/cm1164/answers/ladder0.json');ct=read(ROOT/'generated/cm1164/inputs/ladder0.json')['ciphertext'];o,s,raw=call(dict(ciphertext=ct,model='M1',supplied_naming=truth['key']['reset'],backend='successor_sat'),600,'old1164_K_sat')
 assert o['status']!='UNSAT','FAILED_CONTROL: exact plantedK cannot beUNSAT'
 correct=sum(a==b for a,b in zip(sum(truth['plaintext'],[]),sum(o.get('plaintext',[]),[]))) if o['status']=='SAT' else None
 kb=read(R/'K1164_COMPARISON1167.json');kb.update(SAT_companion=compact(o),SAT_correct=correct,SAT_speedup_lower_bound=600/o['seconds'] if o['status']=='SAT' else None);write(R/'K1164_COMPARISON1167.json',kb)
 import importlib.metadata
 write(R/'SAT_DISPOSITION1167.json',dict(status='PASS',controls=pin(R/'SAT_CONTROLS1167.json'),benchmark=pin(R/'K1164_COMPARISON1167.json'),selected_for_fresh_ladder=o['status']=='SAT',backend='cadical195',python_sat_version=importlib.metadata.version('python-sat'),seed=1167000011,scope='Fixed-namingM1only;unknownnamingM1/M2remainchronological. Learned-clausecompletionofidenticalsuccessortable,notlanguagefitting.'))
 with (ROOT/'notes/ZSUCC_20261107.md').open('a') as f:f.write('\nStage1fixed-namingSATcompanion: sixcompleteoraclesandtwofull-keycontrols pass;old1164K '+str(compact(o))+';correct='+str(correct)+'. This companion is fixed-namingonly and uses the identical successor law.\n')
 clock('stage1_sat_complete',status=o['status'],seconds=o.get('seconds'));checkpoint('stage1 exact fixed-naming successor SAT companion calibration')
if __name__=='__main__':main()
