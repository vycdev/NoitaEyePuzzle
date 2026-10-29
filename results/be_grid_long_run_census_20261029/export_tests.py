import json, importlib.util
from pathlib import Path
p=Path('results/be_grid_long_run_census_20261029');spec=importlib.util.spec_from_file_location('final',p/'finalize.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
g=p/'generated';rows=[{'identity':[1,'T0',None,None]},{'identity':[2,'T0',None,None]},{'footer':2}];cases={'valid':rows,'missing':rows[:1]+rows[-1:],'duplicate':[rows[0],rows[0],rows[-1]],'truncated':rows[:-1],'corrupt':[rows[0],rows[1],{'footer':1}]};out={}
for name,v in cases.items():
 f=g/('export_'+name+'.jsonl');f.write_text(''.join(json.dumps(x)+'\n' for x in v))
 try:m.load(f,2);ok=True
 except (AssertionError,ValueError,KeyError):ok=False
 assert ok==(name=='valid');out[name]=ok
(p/'EXPORT_TESTS.json').write_text(json.dumps(out,indent=2)+'\n')
