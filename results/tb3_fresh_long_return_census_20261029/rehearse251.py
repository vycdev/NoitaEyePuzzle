import json,sys,shutil
from pathlib import Path
from finalize251 import run
P=Path('results/tb3_fresh_long_return_census_20261029');G=P/'generated'/'rehearsal';G.mkdir(exist_ok=True)
def write(name,rows): (G/name).write_text('\n'.join(json.dumps(x,allow_nan=True) for x in rows)+'\n')
ids=[[1,'T0'],[1,'TB3'],[2,'T0'],[2,'TB3']];a=[dict(identity=x,language=('en' if x[0]==1 else 'fi'),book={'id':x[0]},pairs=[dict(scope=s,i=0,j=1,eligible=True,d=1,end=3,body_end=3,opportunities=1,mask_opportunity=False,mask=False,runs=[],returns=0,s2=0,early=0,clipped=False) for s in ('lag64','body')]) for x in ids];b=[dict(identity=x,max_offsets=0,H=[]) for x in ids]
def setup(a,b,footer=4):
 write('test_pairs.jsonl',a+[dict(footer=footer)]);write('test_detector.jsonl',b+[dict(footer=footer)]);write('test_independent_offsets.jsonl',b+[dict(footer=footer)])
setup(a,b);run('test',4,G)
fail=[]
for name,aa,bb,footer in [('duplicate',a[:-1]+[a[0]],b,4),('missing',a[:-1],b,4),('unfinished',a,b,3),('nonfinite',a,[dict(x,max_offsets=float('nan')) for x in b],4)]:
 setup(aa,bb,footer)
 try:run('test',4,G)
 except (ValueError,AssertionError,KeyError,TypeError):fail.append(name)
 else:raise AssertionError(name)
(G/'test_pairs.jsonl').write_text('{bad\n')
try:run('test',4,G)
except ValueError:fail.append('corrupt')
else:raise AssertionError('corrupt')
assert len(fail)==5
(P/'EXPORT_REHEARSAL.json').write_text(json.dumps(dict(status='PASS',valid='pooled EN FI paired writer CSV/JSON',rejected=fail),indent=2)+'\n')
