import importlib.util,json
from pathlib import Path
p=Path(__file__).with_name('run.py'); spec=importlib.util.spec_from_file_location('r153',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
a=[0,1]+[7]*22+[3,4];b=[0,2]+[7]*22+[5,6]; S=[a,b]+[[] for _ in range(7)]; c=m.classes(S)
assert c['R'][0]==list(range(2,24)) and c['eff'][0]==[] and len(c['R'][0])>c['oldN'][0]
mask=m.masks(c,153099998);m.checkm(c,mask);assert all(x[0]==[] for x in mask)
print(json.dumps({'status':'PASS','opening_overlap':len(c['R'][0]),'effective':len(c['eff'][0]),'old_pool':c['oldN'][0],'stage':'supplemental after pilot'}))
