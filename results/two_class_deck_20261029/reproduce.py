"""Replay already frozen seeds to a new ignored directory; preserve all receipts."""
from common import *
import common,run
def main():
 run.verify();start=time.monotonic();replay=GEN/('replay_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));replay.mkdir();(replay/'tmp').mkdir();(replay/'cache').mkdir()
 common.GEN=replay;run.GEN=replay
 def replay_clock(stage):
  charged=time.monotonic()-start;assert charged<14400,'replay cap';print(json.dumps(dict(replay=True,stage=stage,seconds=charged)),flush=True);return charged
 run.clock=replay_clock
 # Selection is historical and frozen, not recalculated from replay outcomes.
 stages=[('pilot',109020000,[x for x in run.cells() if x['level']==3]+run.controls(),64),('screen',109100000,run.cells(read('PILOT.json')['passed_m']),128),('confirm',109200000,read('SCREEN.json')['selected'],256)]
 results=[];manifest=read('GENERATED_MANIFEST.json')
 historical=ROOT/'results/static_label_bias_20261029/generated/pilot_packets.jsonl';assert historical.exists(),'saved Stage0 input unavailable'
 common.node('stage0.cjs',[historical,replay/'dose_packets.jsonl',time.time()+min(2300,14400-(time.monotonic()-start))],'dose.log',2350)
 C=common.card()
 with (replay/'dose_scores.jsonl').open('x') as f:
  for q in common.rows(replay/'dose_packets.jsonl'):
   s=C.score(q)[0];s.update(id=q['id'],trial=q['trial']);f.write(json.dumps(s)+'\n')
 for name in ['dose_packets.jsonl','dose_scores.jsonl']:
  actual=pin(replay/name);expected=next(x for x in manifest['files'] if Path(x['path']).name==name);assert (actual['sha256'],actual['bytes'])==(expected['sha256'],expected['bytes']);results.append(actual)
 for stage,base,cs,n in stages:
  packets=run.generate(stage,base,cs,n);run.score(stage,packets)
  for suffix in ['_packets.jsonl','_scores.jsonl']:
   f=replay/(stage+suffix);expected=next(x for x in manifest['files'] if Path(x['path']).name==f.name);actual=pin(f);assert (actual['sha256'],actual['bytes'])==(expected['sha256'],expected['bytes']);results.append(actual)
 (replay/'REPLAY.json').write_text(json.dumps(dict(status='EXACT',files=results,seconds=time.monotonic()-start),indent=2)+'\n')
 print(str(replay),flush=True)
if __name__=='__main__':main()
