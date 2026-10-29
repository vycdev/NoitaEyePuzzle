import json
from pathlib import Path
import run,pipeline
O=Path(__file__).resolve().parent;G=O/'generated';run.clock('fixture_rebuild_start')
a=G/'fixture_build_a';b=G/'fixture_build_b';a.mkdir(exist_ok=False);b.mkdir(exist_ok=False)
x,_=run.stage('contiguous',341000000,2,'fixture',a);y,_=run.stage('contiguous',341000000,2,'fixture',b)
for suffix in ('_raw.jsonl','_closed.jsonl'):assert run.sha(a/('fixture'+suffix))==run.sha(b/('fixture'+suffix))
assert pipeline.canon(run.aggregate(x))==pipeline.canon(run.aggregate(y)) and pipeline.signs(x)==pipeline.signs(y)
run.dump(O/'FIXTURE_REBUILD.json',{'full_original_and_null_packets':8,'independent_seed_rebuild_byte_identical':True,'final_aggregate_identical':True});run.clock('fixture_rebuild_checkpoint')
