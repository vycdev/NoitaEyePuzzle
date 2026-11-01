print('786_REPORT_STYLE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v3context786 import *
from write786 import run as write_report
from manifest786 import run as manifest
before=digest(read(D/'REPORT_FACTS.json'));write_report();assert digest(read(D/'REPORT_FACTS.json'))==before
r=read(D/'REPAIRS.json');r.append(dict(type='FORMATTING_ONLY_REPORT_READABILITY',scientific_values_changed=False,report_facts_hash=before,change='Spaces and cheapness wording in prose; no table, count, interval, comparison or verdict changes.'));save('REPAIRS.json',r)
s=state();s['repairs']['format']+=1;assert s['repairs']['format']<=3;seal(s)
f=read(D/'FINAL_LABEL.json');f['state_hash']=sha(D/'CONTROL_LEDGER.json');save('FINAL_LABEL.json',f)
v=read(D/'VALIDATION.json');v['repairs']=r;v['delivery_state_hash']=sha(D/'CONTROL_LEDGER.json');save('VALIDATION.json',v)
runpy.run_path(str(D/'syntax786.py'),run_name='__main__');manifest();checkpoint('delivery_report_style',status='DONE')
