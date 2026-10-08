"""Post-freeze steady-state throughput diagnostic; not part of the trial runner."""
import hashlib,json,math,random,time
from pathlib import Path
import run
OUT=run.OUT;ROOT=run.ROOT
lengths=[98,102,117,101,136,123,118,119]
rng=random.Random(2026100890)
case={'language':'EN','alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZ','ciphertext_bodies':[[rng.randrange(83) for _ in range(n)] for n in lengths]}
def maps(seed,count):
 out=[]
 for i in range(count):
  r=random.Random(seed+i);out.append(tuple(r.randrange(26) for _ in range(83)))
 return out
warm=maps(2026100900,16);bench=maps(2026101000,256)
start=time.monotonic();scorer=run.NativeScorer(case,start+1800);initialized=time.monotonic();startup=initialized-start
try:
 w0=time.monotonic();scorer.score_batch(warm);warm_elapsed=time.monotonic()-w0
 t0=time.monotonic();values=scorer.score_batch(bench);batch_elapsed=time.monotonic()-t0
finally:scorer.close()
record={'status':'PASS','diagnostic_only':True,'trial_source_modified':False,'scope':'Synthetic event ids/maps only; frozen first-60% English model; no normalized source window, generated target, candidate, truth, private input, or actual representation read.','body_lengths':lengths,'total_events':sum(lengths),'warmup_maps':len(warm),'warmup_elapsed_seconds':warm_elapsed,'measured_maps':len(bench),'measured_unique_native_requests':len(bench),'batch_scoring_seconds_excluding_model_and_process_startup_and_warmup':batch_elapsed,'steady_state_maps_per_second':len(bench)/batch_elapsed,'extrapolated_seconds_for_200000_unique_maps_excluding_startup':200000*batch_elapsed/len(bench),'model_load_process_startup_seconds':startup,'persistent_process_interleaved_read_write':True,'scores_finite':all(math.isfinite(x) for x in values.values()),'trial_runner_sha256':hashlib.sha256((OUT/'run.py').read_bytes()).hexdigest(),'scorer_binary_sha256':hashlib.sha256((OUT/'contextual_text_scorer.exe').read_bytes()).hexdigest(),'benchmark_source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
with (OUT/'STEADY_STATE_BENCHMARK_V2.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps(record,indent=2))
