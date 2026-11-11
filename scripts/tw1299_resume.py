"""Finish the unchanged Stage1 after a missing executable-bit preparation fault.

The corrected EN baseline runs separately in the one free worker slot. Wait
for FI/B to finish before starting FI/A, keeping at most two numerical workers.
"""
from tw1299_run import *

def run():
    clock('stage1_permission_resume_before');tag='fresh2_fi59_B'
    while True:
        rows=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
        rec=next((x for x in reversed(rows) if x.get('tag')==tag and x['event']=='reap'),None)
        if rec:break
        time.sleep(2)
    sealB='SEAL_'+tag;dump(sealB,dict(sealed_utc=utc(),rows=[{k:v for k,v in rec.items() if k not in ('event','utc')}]))
    old=next(x for x in rows if x.get('tag')=='fresh2_en59_A' and x['event']=='launch')
    # The failed wrapper was polled/reaped in the original batch monitor. Its
    # later assertion prevents its normal receipt; record that error explicitly.
    if not any(x['event']=='reap' and x['pid']==old['pid'] for x in rows):
        event('CHILDREN',dict(event='reap',tag='fresh2_en59_A',pid=old['pid'],returncode=1,reason='Uncredited PermissionError before native launch; original batch poll reaped child, then asserted at batch finalization.'))
    sealF=batch(['fresh2_fi59_A']);checkpoint('stage1_final_A')
    sealE=R/'SEAL_fresh2_en59_A.json'
    while not sealE.exists():time.sleep(2)
    seals=[(['archived2_en59_C','fresh2_en59_C'],'SEAL_archived2_en59_C_fresh2_en59_C'),(['fresh2_fi59_C'],'SEAL_fresh2_fi59_C'),(['archived2_en59_B','fresh2_en59_B'],'SEAL_archived2_en59_B_fresh2_en59_B'),(['fresh2_fi59_B'],sealB),(['fresh2_en59_A'],'SEAL_fresh2_en59_A'),(['fresh2_fi59_A'],sealF)]
    # Execute the unchanged frozen grading and decision statements verbatim.
    tree=ast.parse((ROOT/'scripts/tw1299_run.py').read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='stage1')
    ix=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='rows' for t in n.targets))
    ns=dict(globals(),seals=seals,cases=['archived2_en59','fresh2_en59','fresh2_fi59'])
    exec(compile(ast.Module(body=fn.body[ix:],type_ignores=[]),'unchanged_stage1_grading','exec'),ns)

if __name__=='__main__':run()
