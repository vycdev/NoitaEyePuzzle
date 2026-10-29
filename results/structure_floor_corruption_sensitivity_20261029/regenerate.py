import json,hashlib
from pathlib import Path
import study as S
import finalize as F
old=S.G;S.G=old/'clean';S.G.mkdir(exist_ok=True)
q=S.prepare_packets();v=S.produce(q,'regenerated');F.validate(v,q);tables=F.tables(v);S.dump(S.G/'regenerated_tables.json',tables)
a=S.rows(old/'main_observations.jsonl');assert v==a
assert tables==json.loads((old/'main_tables.json').read_text())
S.dump(S.O/'REGENERATION.json',{'status':'PASS','scientific_fields':'all observations and tables match','observations':len(v),'clean_directory':str(S.G),'command':'PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B results/structure_floor_corruption_sensitivity_20261029/regenerate.py'})
print('clean regeneration PASS',len(v),flush=True)
