print('READY2_763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,runpy,ast
P=pathlib.Path(__file__).resolve().parent
runpy.run_path(str(P/'ready763.py'),run_name='__main__')
sys.path.insert(0,str(P))
from stages763 import *
clock('final_logic2_ready');assert len(load(P/'REPAIRS.json')['logic'])==2
for p in sorted(P.glob('*.py')):ast.parse(p.read_text(),filename=str(p))
for f in ('EYE_IO_CONTROL.json','PACKET_ADAPTER_REHEARSAL.json','SHORT_REDUCER_IDENTITY.json','DESCRIPTIVE_CONSUMER_CONTROLS.json'):assert load(P/f)['status']=='PASS'
protocol=load(P/'PROTOCOL.json');protocol.update(primary=load(P/'POWER.json')['allocation'],final_pilot_base=763120000,final_main_base=763220000,logic_repairs=2,Eye_IO_fence='io763.py; wrong consumer blocked before filesystem access; allow once verified on synthetic backing',rank='literal position graph69; prefix-collapsed63 report-only; raw CM unchanged',validation='validate763.py and validation_core763.py; all physical/null replay,16 balanced full-score/independent counter panels,8 balanced seed-object replays; all tables from sealed rows');save('PROTOCOL.json',protocol)
core=('common763.py','stages763.py','extra763.cpp','keys763.cjs','io763.py','eye763.py','short_tables763.py','validation_core763.py','validate763.py','controls2_full763.py','finish_controls2_763.py','ready763.py','ready2_763.py','prepilot763.py','pilot763.py','main763.py','pre_main763.py','dials763.py','dials763.cpp')
seal=load(P/'PRE_COHORT_SEAL.json');seal.update(clock=clock('before_final_replacement_cohort'),code={f:sha(P/f)for f in core},protocol_sha256=sha(P/'PROTOCOL.json'),input_manifest_sha256=sha(P/'INPUT_PINS.json'),ledger_hash=sha(P/'CONTROL_LEDGER.json'),checklist_hash=sha(P/'CONTROL_CHECKLIST.json'),retired=['generated/retired_logic1','generated/retired_control2'],actual_raw_Eye_opens=0);save('PRE_COHORT_SEAL.json',seal)
