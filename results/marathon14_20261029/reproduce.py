"""Regenerate the frozen pilot into a separate ignored directory, no new inference.
Usage: python results/marathon14_20261029/reproduce.py
The saved packet manifest supplies the expected output hash. One worker only.
"""
from common import *
import common,run
run.verify()
base=GEN/'reproduction171';base.mkdir(exist_ok=False);(base/'tmp').mkdir();(base/'cache').mkdir()
common.GEN=run.GEN=base
# Reproduction writes its own clock; it cannot change the original CLOCK receipt.
start=time.monotonic()
def reproduction_clock(stage):
 elapsed=time.monotonic()-start;assert elapsed<12600
 z=dict(stage=stage,reproduction_elapsed=elapsed,utc=dt.datetime.now(dt.timezone.utc).isoformat())
 with (base/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True);return elapsed
run.clock=reproduction_clock
qs=run.generate('pilot',171020000,ENCODERS,32,True);ss=run.score('pilot',qs)
manifest=read('GENERATED_MANIFEST.json');checks=[]
for name in ['pilot_packets.jsonl','pilot_scores.jsonl']:
 actual=pin(base/name);expected=next(x for x in manifest['files'] if Path(x['path']).name==name);assert actual['sha256']==expected['sha256'] and actual['bytes']==expected['bytes'];checks.append(dict(name=name,sha256=actual['sha256'],bytes=actual['bytes']))
(base/'REPRODUCTION.json').write_text(json.dumps(dict(status='PASS',checks=checks),indent=2)+'\n')
print('PASS: exact frozen288-packet pilot and allscores; original receipts untouched.')
