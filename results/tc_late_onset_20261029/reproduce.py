"""Reproduce frozen outputs into a NEW ignored directory; no historical writes."""
from common import *
import common,run
def main():
 run.verify();started=time.monotonic();dest=GEN/('replay_'+dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));dest.mkdir();(dest/'tmp').mkdir();(dest/'cache').mkdir()
 expected={Path(x['path']).name:x for x in read('GENERATED_MANIFEST.json')['files']};common.GEN=dest;run.GEN=dest
 def tick(stage):
  elapsed=time.monotonic()-started;assert elapsed<12600;print(json.dumps(dict(stage=stage,reproduction_seconds=elapsed)),flush=True);return elapsed
 run.clock=tick
 cs=read('SCREEN.json')['selected'];arms=read('PILOT.json')['passed'];checks=[]
 for stage,base,ids,n in [('pilot',121020000,run.ARMS,32),('screen',121100000,arms,128),('confirm',121200000,cs,256)]:
  if not ids:continue
  qs=run.generate(stage,base,ids,n);run.score(stage,qs)
  for suffix in ['_packets.jsonl','_scores.jsonl']:
   p=dest/(stage+suffix);x=pin(p);e=expected[p.name];assert (x['sha256'],x['bytes'])==(e['sha256'],e['bytes']);checks.append(x)
 (dest/'REPLAY.json').write_text(json.dumps(dict(status='EXACT',files=checks,seconds=time.monotonic()-started),indent=2)+'\n');print(dest)
if __name__=='__main__':main()
