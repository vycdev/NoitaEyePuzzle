import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common756 import *
import stage1_756 as T
from extras756 import build
clock('stage1_empty_rebuild_before');d=G/'stage1_empty_rebuild';d.mkdir(exist_ok=False);shutil.copyfile(P/'STAGE0_CHECKPOINT.json',d/'STAGE0_CHECKPOINT.json');T.P=d;T.G=d;T.clock=lambda name:clock('rebuild_'+name)
T.save=lambda name,value,base=None:save(name,value,d if base is None else base)
T.checkpoint=lambda name,t0,**data:save('REBUILD_CHECKPOINT.json',dict(seconds=time.monotonic()-t0,**data),d)
T.main();comp={}
for name in('EVENTS.json','J_GAP.json','CLUSTERS.json','STAGE1_FREEZE.json'):
 assert objsha(load(P/name))==objsha(load(d/name)),name;comp[name]=sha(d/name)
build();build(d);assert objsha(load(P/'EVENT_RAW_AND_CLUSTER_SUPPLEMENT.json'))==objsha(load(d/'EVENT_RAW_AND_CLUSTER_SUPPLEMENT.json'))
save('STAGE1_REBUILD.json',dict(status='PASS',new_draws=0,compared=comp,supplement_canonical_equal=True,empty_directory=str(d.relative_to(ROOT))));clock('stage1_empty_rebuild_checkpoint')
