"""Post-exposure continuation: sealed numerical output then authenticated comparisons."""
import json, pathlib,sys,statistics,time,hashlib
from continuation_consumer import *
from continuation_report import aggregate,compare,candidate,bootstrap

def data(d,name):return json.loads((d/name).read_text())
def selected(d):
 rows=select();dump(d/'selected.json',rows);return rows

def measure_all(d,n):
 rows=data(d,'selected.json');start=time.monotonic();v=[measure(q) for q in rows[:n]];dump(d/f'metrics_{n}.json',v);return time.monotonic()-start

def numerical(d):
 rows=data(d,'metrics_256.json');trials=json.loads((SRC/'MAIN_PROTOCOL.json').read_text())['trials']
 ent=next(x for x in json.loads((SRC/'GENERATED_MANIFEST.json').read_text())['files'] if x['path']=='generated/main_bootstrap.json');p=SRC/ent['path'];assert digest(p)=={k:ent[k] for k in ('bytes','sha256')};draws=json.loads(p.read_text())['draws'];write_report(d,rows,trials,draws)

def write_report(d,rows,trials,draws):
 z=aggregate(rows,trials);dump(d/'aggregate.json',z);boot=bootstrap(rows,draws);dump(d/'paired_bootstrap.json',boot)
 lines=['# Continuation numerical report','', 'Counts in passage / extras / signed offset / closure / noncommutation / triangle order. AT_LEAST closure is a floor certificate.','','| Arm | Control | Language | Six hits | Joint | Median S2 | Median E8 |','|---|---|---|---|---:|---:|---:|']
 for a in ARMS:
  for c in ('','_NULL'):
   for lang in ('all','en','fi'):
    q=z[a+c][lang];six='/'.join(str(q['six'][k]) for k in FLOORS);lines.append(f"| {a} | {'null' if c else 'original'} | {lang} | {six} | {q['joint']} | {q['S2_median']} | {q['E8_median']} |")
 lines+=['','Paired differences use original-minus-own-null differences of medians for S2/E8 and hit-rate differences for floors and joint; intervals use saved whole-group resamples.','','| Arm | S2 difference [95%] | E8 difference [95%] | Six hit-rate differences | Joint difference [95%] |','|---|---|---|---|---|']
 for a in ARMS:
  x,y=z[a]['all'],z[a+'_NULL']['all'];b=boot[a];s=x['S2_median']-y['S2_median'];e=(x['E8_median']-y['E8_median'] if x['E8_median'] is not None and y['E8_median'] is not None else None);fs='/'.join(str((x['six'][k]-y['six'][k])/len(trials)) for k in FLOORS);j=(x['joint']-y['joint'])/len(trials)
  lines.append(f"| {a} | {s} {b['S2']} | {e} {b['E8']} | {fs} | {j} {b['joint']} |")
 (d/'numerical.md').write_text('\n'.join(lines)+'\n')

def comparison(d):
 rows=data(d,'metrics_256.json');dump(d/'discrepancies.json',compare(rows));score=SRC/'generated/main_scores.jsonl';tc7=[x for x in map(json.loads,score.open()) if x['id']=='TC7'];dump(d/'candidate.json',candidate(rows,tc7))
if __name__=='__main__':
 mode=sys.argv[1];d=pathlib.Path(sys.argv[2]);d.mkdir(parents=True,exist_ok=True)
 if mode=='select': print('selected',len(selected(d)))
 elif mode=='measure':print('seconds',measure_all(d,int(sys.argv[3])))
 elif mode=='numerical':numerical(d)
 elif mode=='compare':comparison(d)
