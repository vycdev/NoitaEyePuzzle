print('782_PREPARE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
def run():
 import controls782 as T,power782 as P
 T.run();P.rehearsal()
 r=read(D/'REPAIRS.json');r['bookkeeping'].append(dict(issue='Before first fresh cohort, The provisional Omega-band interpretation of B15 was corrected to751 masked Pearson b before any fresh draw. The allowed four receipts have no Eye b target, so b placement/B15 are LATE_DESCRIPTIVE_UNAVAILABLE; Omega_relative15/total_B15 remain separately named. Full serialized controls rerun under final fields; no cohort value changed.'))
 save('REPAIRS.json',r);s=state()if False else read(D/'CONTROL_LEDGER.json');s['repairs']=r;seal(s)
 c=read(D/'CONTROL_CHECKLIST.json')
 for x in c['items']:
  if x['name']=='instrument':x['receipt']='PRE_COHORT_INSTRUMENT_ADAPTER.json'
  if x['name']=='whole rule power exact boundaries':x['receipt']='PRE_COHORT_POWER_ADAPTER.json'
 save('CONTROL_CHECKLIST.json',c)
 checkpoint('stage0_final',passed=True)
