"""Same frozen ladder, fresh seeds and path-only timed-child adapter."""
from tq1283_v2_common import *
from tq1283_v2_model import make,lm_score
CAP=1200
tree=ast.parse((ROOT/'scripts/tq1283_run.py').read_text())
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'launch_batch','grade','cases','run'}]
# One literal child entry-point path changes; no solver or controller logic.
for node in nodes:
    for v in ast.walk(node):
        if isinstance(v,ast.Constant) and v.value=='scripts/tq1283_child.py':v.value='scripts/tq1283_v2_child.py'
exec(compile(ast.Module(body=nodes,type_ignores=[]),'tq1283_run.py:path_adapter','exec'),globals())
def freeze():
    clock('v2_freeze_before');old=read(ROOT/'results/tcladder_1283_20261110/PROTOCOL.json')
    old.update(frozen_utc=utc(),source_restart='Three decoder-training works overlapped concurrent1282 plants, absent from origin at the original audit. Original runs retained as diagnostics; no original success credit. All replacement training works and retained heldout/plant works alias-audited at the new revision. Fresh primary source/key seeds.',stage1=[dict(tag=f'p29_{lang}',p=29,language=lang,seed=1283060029000+i,kind='plant',book_index=i) for i,lang in enumerate(('en','fi'))]+[dict(tag='p29_shuffle',p=29,language='en',seed=1283060029010,kind='shuffled',book_index=0),dict(tag='p29_free',p=29,language='fi',seed=1283060029011,kind='free',book_index=1)],pins=[pin(p) for p in sorted((ROOT/'scripts').glob('tq1283_*.py')) if p.name not in ('tq1283_finish.py','tq1283_replay.py')]+[pin(ROOT/'scripts/tq1283_search.cpp'),pin(ROOT/'scripts/rx1254_soft.py'),pin(ROOT/'scripts/nh1266_soft.py'),pin(ROOT/'scripts/m74g_1014_v3.py'),pin(ROOT/'scripts/fs1076_readability.py'),pin(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')],binary=pin(G/'search'),LM=pin(R/'LM.json'),sources=pin(R/'SOURCES.json'))
    dump('PROTOCOL',old);dump('STAGES',dict(stage0='PASS',stage1='PENDING',stage2='CONDITIONAL',stage3='CONDITIONAL'));clock('v2_frozen_after');checkpoint('source-disjoint restart frozen before fresh plants')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='freeze':freeze()
    else:run()
