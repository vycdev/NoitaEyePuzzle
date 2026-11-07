"""Two exact consumer control suites and true/false affine-coordinate controls."""
from af1162_common import *
from concurrent.futures import ThreadPoolExecutor
clock('stage1_start')
def control(encoding):
    attempts=[]
    for cap in (120,600):
        out=G/f'outputs/control_{encoding}_{cap}.json';run=child('scripts/af1162_controls.py',[encoding,out],cap,f'control_{encoding}_{cap}')
        o=read(out) if run['returncode']==0 and out.exists() else dict(status='CAPPED')
        attempts.append(dict(cap=cap,result=o,child=run))
        if o['status']=='PASS':break
        if run['returncode'] not in (124,125):raise RuntimeError(('FAILED_CONTROL',encoding,run))
    return dict(encoding=encoding,attempts=attempts,status=attempts[-1]['result']['status'])
with ThreadPoolExecutor(max_workers=2) as pool:race=list(pool.map(control,['BITSET','CP']))
passed=[r for r in race if r['status']=='PASS']
winner=min(passed,key=lambda r:sum(a['child']['wall_seconds'] for a in r['attempts']))['encoding'] if passed else None
write(R/'CONTROL_RACE1162.json',dict(rows=race,winner=winner,status='PASS' if passed else 'CAPPED',race='Both started concurrently; first full suite PASS wins; each suite includes reduced exhaustive oracle, two proved faults and injectivity mutant.'))
rows=[]
names=list(range(83));random.Random(1162000000).shuffle(names)
positive=dict(n=83,maps=[[[names[x],names[(a*x+b)%83]] for x in range(83)] for a,b in [(2,0),(1,1),(3,7)]])
negative=dict(n=83,maps=[[[0,1],[1,0],[2,2],[3,3]]])
for kind,spec,want in [('hidden_coordinate',positive,'SAT'),('provably_false',negative,'UNSAT')]:
    attempts=[]
    for script,cap in [('af1162_coord.py',120),('af1162_coord_exact.py',600)]:
        inp=G/f'inputs/coord_control_{kind}.json';out=G/f'outputs/coord_control_{kind}_{cap}.json';write(inp,dict(spec,seconds=cap-1))
        run=child('scripts/'+script,[inp,out],cap,f'coord_control_{kind}_{cap}')
        o=read(out) if run['returncode']==0 and out.exists() else dict(status='CAPPED')
        attempts.append(dict(child=run,result=o))
        if o['status']!='CAPPED':assert o['status']==want,('FAILED_CONTROL',kind,o);break
    rows.append(dict(kind=kind,expected=want,status=attempts[-1]['result']['status'],attempts=attempts))
write(R/'AFFCOORD_CONTROLS1162.json',dict(rows=rows,status='PASS' if all(r['status']==r['expected'] for r in rows) else 'CAPPED',false_proof='An affine map fixing two distinct coordinates has a=1,b=0 and cannot swap0and1.',added_implementation='Exact82multiplier algebra copied by AST from pinned affine_algebra_probe.py; all contradiction traces independently verified. Original CP is retained as fallback. This extra encoding addresses the requested settled AFFCOORD verdict without changing its condition.'))
clock('stage1_complete',winner=winner,controls=[r['status'] for r in race],coordinates=[r['status'] for r in rows])
checkpoint('stage1 reduced consumer oracle race and true false coordinate controls')
