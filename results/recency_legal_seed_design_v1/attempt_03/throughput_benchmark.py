"""Truth-free persistent native scorer throughput benchmark; uses synthetic body ids."""
import json,random,time,math
from pathlib import Path
import run
OUT=run.OUT
lengths=[98,102,117,101,136,123,118,119]
rng=random.Random(2026100890)
case={'language':'EN','alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZ','ciphertext_bodies':[[rng.randrange(83) for _ in range(n)] for n in lengths]}
maps=[]
for i in range(16):
 r=random.Random(2026100890+i+1);maps.append(tuple(r.randrange(26) for _ in range(83)))
start=time.monotonic();scorer=run.NativeScorer(case,start+600)
try:values=scorer.score_batch(maps)
finally:scorer.close()
elapsed=time.monotonic()-start
row={'status':'PASS','scope':'Synthetic event streams/maps only; pinned first-60% EN model; no source windows, generated targets, candidate data, truth, private inputs, or actual representations read.','body_lengths':lengths,'total_events':sum(lengths),'maps_scored':len(values),'unique_native_requests':len(scorer.cache),'elapsed_seconds':elapsed,'maps_per_second':len(values)/elapsed,'extrapolated_seconds_for_200000_scores':200000*elapsed/len(values),'persistent_process_with_interleaved_request_response':True,'all_scores_finite':all(math.isfinite(x) for x in values.values())}
with (OUT/'SCORE_THROUGHPUT_BENCHMARK.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(row,f,indent=2);f.write('\n')
print(json.dumps(row,indent=2))
