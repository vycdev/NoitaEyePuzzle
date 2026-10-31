print('771_LOGIC_REPAIR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common771 import *
def run():
 clock('logic_repair1_before');native();folder=G/'retired_logic1';folder.mkdir(exist_ok=True);moved=[]
 for name in ['source_audit','frontier','pilot','fixtures','empty_rebuild']:
  old=G/name
  if old.exists():old.rename(folder/name);moved.append(str(old.relative_to(ROOT)))
 if(G/'source_predictions.json').exists():(G/'source_predictions.json').rename(folder/'source_predictions.json')
 names=['CONTROL_LEDGER.json','CONTROL_SEAL.json','CONTROL_CHECKLIST.json','FINALIZER_REHEARSAL.json','FAULTY_CONSUMERS.json','PRE_COHORT_SEAL.json','SOURCE_AUDIT.json','SOURCE_PREDICTION_SEAL.json','FRONTIER_TABLES.json','FRONTIER_RANK.json','CHOSEN.json','PILOT_TABLES.json','PILOT_VALIDATION.json','POWER.json','POWER_BOUNDARIES.json','MAIN_FORECAST.json','CONTROL_TABLES_REBUILD.json','SOURCE_MERGE_PREDICTIONS_LATE.json']
 for name in names:
  if(P/name).exists():save(name,load(P/name),folder)
 r=load(P/'REPAIRS.json');r['logic'].append(dict(number=1,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),event='COHERENT_FULL_ROW_FIXTURES',detail='Negative control rows had zero passages but a nonzero component graph. Negatives now fail S2 at44 while preserving a coherent nonempty graph; E8, reduced-bin bounds and zero-passage graph checks are enforced. Scientific laws, dials, CM, source rank, key/null channels and success rules unchanged. Source audit, frontier and pilot are retired and redrawn under fresh ranges before main.',retired_path=str(folder.relative_to(ROOT)),fresh_bases=dict(source_audit=771410000,frontier=771420000,pilot=771430000)));save('REPAIRS.json',r)
 from control771 import run as controls
 controls()
 # Source/menu and every verdict consumer are frozen before the redraw.
 save('LOGIC_REPAIR1_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),retired=moved,retired_receipt_hashes={f.name:sha(f)for f in folder.iterdir()if f.is_file()},code={f.name:sha(f)for f in P.iterdir()if f.suffix in ['.py','.cjs','.cpp']},repairs=sha(P/'REPAIRS.json'),scientific_settings_sha256=sha(P/'SETTINGS.json'),new_source_settings=0))
 from source771 import run as source
 source()
 from decision771 import state
 save('PRE_COHORT_SEAL.json',dict(status='SEALED_REPAIR1_BEFORE_REDRAW_CIPHER',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code={f.name:sha(f)for f in P.iterdir()if f.suffix in ['.py','.cjs','.cpp']},settings=sha(P/'SETTINGS.json'),controls=sha(P/'CONTROL_LEDGER.json'),source_prediction=sha(P/'SOURCE_PREDICTION_SEAL.json')))
 from campaign771 import frontier,pilot
 frontier();pilot()
 from validate771 import preflight
 preflight()
 from rebuild771 import run as rebuild
 rebuild();save('LOGIC_REPAIR1_COMPLETION.json',dict(status='PASS',clock=clock('logic_repair1_checkpoint'),new_choice=load(P/'CHOSEN.json'),new_power=load(P/'POWER.json')['powered'],logic_repairs=1,retired_unpooled=True))
