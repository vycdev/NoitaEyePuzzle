print('787_FREEZE_AUDIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
def run():
 initial=read(D/'PRECOHORT_SEAL.json')['code'];now={p.name:filehash(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']};changed={p:dict(before=h,after=now[p])for p,h in initial.items()if now.get(p)!=h}
 assert set(changed)<= {'cohort787.py'},changed
 if changed:
  current=(D/'cohort787.py').read_text();old=current.replace("    if stage=='main'and a=='R63_SB3L'and accepted>=read(D/'MAIN_ALLOCATION.json')['r63n']//2:continue\n",'').replace(" if stage=='main':expected['R63_SB3L']=read(D/'MAIN_ALLOCATION.json')['r63n']//2\n",'').replace(";validate(rr,expected,stage,read(D/'PLAN_EXPECTATIONS.json')if(D/'PLAN_EXPECTATIONS.json').exists()else None,balanced=stage!='main'or expected['R63_SB3L']==n//2)",";validate(rr,expected,stage,read(D/'PLAN_EXPECTATIONS.json')if(D/'PLAN_EXPECTATIONS.json').exists()else None)")
  assert hashlib.sha256(old.encode()).hexdigest()==initial['cohort787.py'],'only documented allocation adapter differs'
  a=read(D/'MAIN_ALLOCATION.json');assert a['n']==a['r63n']==4096 and a['shrinks']==[]
 write(D/'CODE_FREEZE_AUDIT.json',dict(passed=True,changed_since_precohort=changed,qualification='The only existing-code change adds the predeclared R63 shrink quota guard/validator. It is inactive throughout all retained cohorts: stage pilot/rehearsal guard false, main accepted<2048 while R63 quota=2048 per worker. Reverse reconstruction reproduces the exact pre-cohort source hash. No key/source/codec/detector/reducer/row/decision value changes. Table/export and descriptive/validation/delivery helpers added later are separately labelled.',unchanged_core={p:now[p]for p in ['adapter787.py','decision787.py','decoder787.py','keys787.cjs','keyexec787.py','common787.py']},new_helpers=sorted(set(now)-set(initial))))
if __name__=='__main__':run()
