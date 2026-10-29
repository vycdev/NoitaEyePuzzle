# Post-pilot receipt repair: frozen calculation, JSON conversion only.
import importlib.util,json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('analysis',p/'analysis_step161.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def save(path,x):path.write_text(json.dumps(x,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else str(v))+'\n')
m.save=save
print(json.dumps(m.pilot(json.loads((p/'generated/pilot_scores.json').read_text())),default=lambda v:v.item()))
