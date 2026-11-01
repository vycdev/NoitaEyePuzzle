"""Relocate explicitly named scientific dependencies; never import old runners."""
print('795_SETUP_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import ast,hashlib,json,pathlib
D=pathlib.Path(__file__).resolve().parent;R=D.parents[1]
items={
 'source_model795.py':'results/low_density_discovery_20261031/generated/code/model518.py',
 'source_bounds.py':'results/low_density_discovery_20261031/generated/code/source_bounds.py',
 'source_probability.py':'results/low_density_discovery_20261031/generated/code/source_probability.py',
 'encoder_template795.py':'results/low_density_discovery_20261031/generated/code/encoder476.py',
 'sat_template795.py':'results/low_density_discovery_20261031/generated/code/sat555.py',
 'methods_template795.py':'results/solver_portfolio_eye_20261031/methods753.py',
 'direct795.py':'results/solver_portfolio_eye_20261031/direct749.py',
 'laws795.py':'results/delayed_open_rung_20261031/laws785.py',
 'cnf_model795.py':'results/delayed_open_rung_20261031/cnf_model785.py'}
rows=[]
for dst,src in items.items():
 s=(R/src).read_text();t=s
 if dst=='laws795.py':t=t.replace('from common785 import *','from common795 import *')
 if dst=='cnf_model795.py':
  t=t.replace('from laws785 import *','from laws795 import *').replace("REPO/'results/solver_portfolio_eye_20261031/direct749.py'","D/'direct795.py'").replace("OLD/'generated/code/encoder476.py'","D/'encoder_template795.py'").replace("FAIR/'generated/backend/methods753.py'","D/'methods_template795.py'").replace("OLD/'generated/code/sat555.py'","D/'sat_template795.py'")
 (D/dst).write_text(t)
 rows.append(dict(source=src,destination=dst,source_sha256=hashlib.sha256(s.encode()).hexdigest(),copy_sha256=hashlib.sha256(t.encode()).hexdigest(),changes='path/import relocation only' if s!=t else 'byte identical'))
(D/'RELOCATION.json').write_text(json.dumps(rows,indent=2)+'\n')
# Record only the scientific dependencies used. Never open historical answers.
prior=json.loads((R/'results/delayed_open_rung_20261031/INPUT_PINS.json').read_text())
expected={x['path']:x['sha256'] for x in prior}
for row in rows:
 if row['source'] in expected:assert row['source_sha256']==expected[row['source']]
pins=[]
for name in [*items.values(),'results/key_selected_return_20261031/boot754.py','results/legal_segmentation_20261101/watch792.cpp','results/delayed_open_rung_20261031/INPUT_PINS.json','results/delayed_open_rung_20261031/REPRODUCE.md']:
 b=(R/name).read_bytes();pins.append(dict(path=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
(D/'INPUT_PINS.json').write_text(json.dumps(pins,indent=2)+'\n')
print('795_RELOCATION_DONE',len(rows),flush=True)
