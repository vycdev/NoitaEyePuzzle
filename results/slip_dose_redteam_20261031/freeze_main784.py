print('784_FREEZE_MAIN_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter784 import *
import decision784,importlib
importlib.reload(decision784)
from decision784 import *
expect={k:{'hash':digest(T.plan780(k,3 if k=='SB3L' else 0)),'sites':len(T.plan780(k,3 if k=='SB3L' else 0)['sites'])} for k in ['SB3L','F1L','W1','W2']};write(D/'PLAN_EXPECTATIONS.json',expect)
rows=[json.loads(l) for slot in [0,1] for l in (G/'pilot'/f'part{slot}'/'rows.jsonl').open()];counts=dict(Counter(r['id'] for r in rows));assert validate(rows,counts,'pilot')
faults=[]
for name,change in [('far sites kept',lambda r:r.update(plan_hash=digest(T.plan780('W2',0)))),('BACK to K0',lambda r:r.update(text_kind='SB3L',settling=3)),('LATE5 from event bins',lambda r:r.update(LATE5=not r['LATE5']))]:
    rr=copy.deepcopy(rows);r=next(r for r in rr if r['id']==('K0_F1L' if name=='BACK to K0' else 'Q6'));change(r)
    try:validate(rr,counts,'pilot');caught=False
    except AssertionError:caught=True
    assert caught,name;faults.append({'consumer':name,'rejected':True})
st=state();assert st['failed_control'];st['cohort_started']=True;st['complete']=False;seal(st)
write(D/'MAIN_FREEZE.json',{'utc':utc(),'allocation':read(D/'MAIN_ALLOCATION.json'),'ledger_hash':filehash(D/'CONTROL_LEDGER.json'),'files':{p.name:filehash(p) for p in D.iterdir() if p.suffix in ['.py','.cpp','.cjs']},'postpilot_validation_strengthening':{'same_pilot_values':True,'all_rows_pass':len(rows),'actual_faults':faults,'scope':'LATE_CONTROL; no inference rescue'},'no_outcome_selection':True})
checkpoint('main_freeze',counts=counts,status='DESCRIPTIVE_CENSUS_FAILED_CONTROL')
