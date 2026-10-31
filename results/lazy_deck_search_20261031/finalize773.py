print('773_FINALIZER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
from consumers773 import finalize,render
clock('finalizer_before')
state=read('CONTROL_STATE.json');repairs=read('REPAIRS.json');gate=read('INSTRUMENT_GATE.json')
ledger=dict(controls_pass=state['pass_all'],mandatory_complete=all((ROOT/p).exists() for p in ['RANDOM_FRESH.json','LANDSCAPE_ROWS.json','INSTRUMENT_GATE.json','FULL_SIZE_ROWS.json','GRADE_ROWS.json']),repairs=repairs,instrument_pass=gate['pass_all'],rstar=read('SLOPE.json')['rstar'],search_rows=gate['anneal']+gate['random'],startup_stalls=len((ROOT/'STARTUP_STALLS.jsonl').read_text().splitlines()) if (ROOT/'STARTUP_STALLS.jsonl').exists() else 0,stage3=read('STAGE3_STATUS.json')['status'],R50=read('R50.json')['status'])
save('LEDGER.json',ledger);save('LEDGER_SEAL.json',dict(sha256=sha(ROOT/'LEDGER.json')));save('FINAL_LABEL.json',finalize(ROOT));(ROOT/'FINAL_LABEL.md').write_text(render(ROOT));print(finalize(ROOT),flush=True)
clock('finalizer_checkpoint')
