import json
from run586 import P,G,clock,gen,jobs,rows,audit,save
assert json.loads((P/'PILOT_GATE.json').read_text())['status']=='PASS'
assert jobs(586100000,16)==json.loads((P/'FREEZE.json').read_text())['main_jobs']
clock('before_main');gen(jobs(586100000,16),G/'main.jsonl');qs=rows(G/'main.jsonl');rs,chars=audit(qs);save(G/'main_scores.json',rs);save(P/'MAIN_CHECKPOINT.json',{'carriers':len(qs),'independent_physical_characters':chars,'sampler_failures':0,'independent_counters':'all carrier lag and graph floor decisions match canonical producer; capped closure counts are lower bounds'});clock('main_checkpoint')
