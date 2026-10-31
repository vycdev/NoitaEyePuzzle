print('772_RESUME_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import cohort772 as H
def pilot():
 clock('no_value_fix1_before');pins=read(D/'PRECOHORT_SEAL.json')['code'];paths=[G/'pilot'/(n+'.jsonl')for n in['rows','packets','sources']];before={p.name:sha(p)for p in paths};rs=list(rows(paths[0]));counts=dict(collections.Counter(r['id']for r in rs));assert counts=={'R63_B3':256,'K0_W1':256,'K0_F1':256,'K0_B3':256,'R63_W2':256,'R63_B3_NULL':64};assert len(list(rows(paths[1])))==1344;assert read(G/'pilot/TIMING.json')['counts']==counts
 fix=dict(kind='no_value',ordinal=1,issue='Completed pilot clock received own_cpu_seconds twice; all cohort files and TIMING had already closed/saved.',values_changed=False,redraw=False,cohort_hashes=before,files=[dict(name=n,frozen_before_sha256=pins[n],after_sha256=sha(D/n))for n in['cohort772.py','validate772.py']],audit_change='Permit only authenticated allowed no-value fix hashes; retain original PRECOHORT_SEAL unchanged.')
 save('NO_VALUE_FIXES.json',[fix]);rep=read(D/'REPAIRS.json');rep['no_value_repairs']=1;rep['postcohort_no_value']=[fix];save('REPAIRS.json',rep);s=state();s['no_value_repairs']=1;seal(s)
 original_run,original_save=H.run,H.save
 def saved_run(*args,**kw):return read(G/'pilot/TIMING.json')
 def saved_save(name,obj,*args,**kw):return original_save('RESUME_PRECOHORT_SEAL.json'if name=='PRECOHORT_SEAL.json'else name,obj,*args,**kw)
 H.run=saved_run;H.save=saved_save
 try:H.pilot()
 finally:H.run=original_run;H.save=original_save
 after={p.name:sha(p)for p in paths};assert before==after;save('NO_VALUE_FIX1_REPLAY.json',dict(files_before=before,files_after=after,byte_identical=True,counts=counts,actual_production_pilot_finalization=True));checkpoint('stage3_resume')
if __name__=='__main__':globals()[sys.argv[1]]()
