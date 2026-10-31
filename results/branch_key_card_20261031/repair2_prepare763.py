print('REPAIR2_PREPARE763',flush=True)
import faulthandler;faulthandler.enable()
import pathlib,json,shutil,sys
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';ret=G/'retired_control2';ret.mkdir(exist_ok=True)
for n in ('PILOT_TABLES.json','PILOT_TIMING.json','PILOT_CHECKPOINT.json','PILOT_KILLS.json','MAIN_ALLOCATION.json','MAIN_PREFLIGHT.json','PRE_COHORT_SEAL.json','CONTROL_CHECKLIST.json','CONTROL_LEDGER.json','CONTROL_SEAL.json','REPORT_ONLY_STATUS.json','common763.py','stages763.py','eye763.py'):
 if(P/n).exists():shutil.copy2(P/n,ret/n)
for stage in ('pilot','main'):
 if(G/stage).exists():(G/stage).rename(ret/stage)
p=P/'stages763.py';s=p.read_text().replace("run_cohort('pilot',256,763110000,64)","run_cohort('pilot',256,763120000,64)").replace("run_cohort('main',a['n'],763210000,a['null_n'],a['report_n'])","run_cohort('main',a['n'],763220000,a['null_n'],a['report_n'])");s=s.replace("('common763.py','extra763.cpp','stages763.py')","('common763.py','extra763.cpp','stages763.py','io763.py','eye763.py')");p.write_text(s)
r=json.loads((P/'REPAIRS.json').read_text());r['logic'].append(dict(number=2,decision='REPAIR2_DECISION.json',wrong_value='control readiness credit before actual wrong-reader/long-consumer and packet-adapter rehearsal',retired='generated/retired_control2',fresh_pilot_base=763120000,fresh_main_base=763220000));(P/'REPAIRS.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
sys.path.insert(0,str(P))
from stages763 import *
clock('logic2_prepare');native();controls_and_power();clock('logic2_base_controls_complete')
