import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from model758 import *
clock('budget_control_before');d=G/'budget_rehearsal';d.mkdir(exist_ok=False);actual=load(P/'CONTROL_LEDGER.json');r=decorated(next(stream(G/'fresh/rows.jsonl')));eye=dict(estimate=.55,lower=.4,upper=.7,low_q975={m:.3 for m in MACHINES},high_q025={m:.7 for m in MACHINES});out=[]
for field,limit in [('postblock_no_value',2),('wrong_value_logic',2),('formatting',3)]:
 for n in(limit,limit+1):
  state=copy.deepcopy(actual);state.update(controls_pass=True,complete=True,gate_pass=True);state['repairs'][field]=['fixture']*n;save('CONTROL_LEDGER.json',state,d);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(d/'CONTROL_LEDGER.json')),d);z=finalizer([r],eye,d/'CONTROL_LEDGER.json');assert z['label']==('FAILED_CONTROL'if n>limit else'MIXED');out.append(dict(field=field,n=n,label=z['label']))
# Fresh production accounting is separate from pre-fresh implementation adapters.
assert load(P/'FRESH_VALIDATION.json')['status']=='PASS'
for pin in load(P/'AUTHENTICATION.json')['pins']:assert sha(ROOT/pin['path'])==pin['sha256']
save('BUDGET_AND_PIN_CONTROL.json',dict(status='PASS',cases=out,all_inherited_pins_unchanged=True,production_fresh_validation=True));clock('budget_control_checkpoint')
