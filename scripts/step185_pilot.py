import collections, hashlib, itertools, json, pathlib, sys, time, datetime
sys.path.insert(0,'scripts')
import step185_counter as d
out=pathlib.Path('results/self_window_encoder_screen_20261029'); start=time.monotonic()
def checkpoint(s):
 with (out/'CLOCK.jsonl').open('a') as f: f.write(json.dumps({'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage_elapsed':time.monotonic()-start})+'\n')
checkpoint('pilot_before')
checks=0
for n in range(4,9):
 for a in itertools.product(range(2),repeat=n):
  for b in itertools.product(range(2),repeat=n):
   for cut in (0,1):
    assert sorted(d.windows(a,b,cut,cut,minlen=4))==d.fast_windows(a,b,cut,cut,minlen=4)
    checks+=1
  for lag in range(1,n):
   assert sorted(d.windows(a,a,0,0,lag,minlen=4))==d.fast_windows(a,a,0,0,lag,minlen=4); checks+=1
# Deterministic control permutes only second copy, preserving histograms and protected cross blocks.
plants=controls=0
for seed in range(32):
 pattern=[(i*7+seed)%83 for i in range(23)]+[(7+seed)%83,(14+seed)%83,(21+seed)%83]
 body=[(i*13+seed)%83 for i in range(100)]
 body[25:51]=pattern; body[60:86]=[(x+30)%83 for x in pattern]
 other=[[((j+20)*5)%83]*100 for j in range(8)]
 b=[body]+other; c=[body.copy()]+[x.copy() for x in other]; c[0][60:86]=reversed(c[0][60:86])
 assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(b,c))
 assert all(x[:25]==y[:25] and x[86:]==y[86:] for x,y in zip(b,c))
 assert all(x==y for x,y in zip(b[1:],c[1:]))
 pb=d.fast_scan(b,d.cuts_for(b)); pc=d.fast_scan(c,d.cuts_for(c))
 plants+=any(w[0]==0 and w[1]==35 and w[4]>=26 and w[7]==0 for w in pb)
 controls+=any(w[0]==0 and w[1]==35 and w[4]>=26 and w[7]==0 for w in pc)
checkpoint('fixtures_complete')
receipt={'exhaustive_comparisons':checks,'plants':plants,'matched_controls':controls,'pairs':32,'preserved':'per-body histograms, protected first 25 and last 14 positions, all other bodies and hence their cross-blocks','fixture_note':'explicit detector capability fixture; 83-label alphabet, deterministic; does not claim a representative source prior','capability_pass':plants>=29 and controls<=3}
(out/'PILOT.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt),flush=True)
