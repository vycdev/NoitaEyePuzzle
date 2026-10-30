"""Resolve the requested saved P5 path; unchanged gap/corner consumers."""
from common735 import *
from census735 import packetrow
import itertools

def run():
 clock('stage3_P5_path_resolution_before');base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/coded_input_deck_20261030');pk=base/'generated/main_packets.jsonl';rw=base/'generated/main_rows.jsonl';counts=collections.Counter();t=time.monotonic()
 with (G/'census_completed_rows.jsonl').open('a') as out,pk.open() as pf,rw.open() as rf:
  for pl,rl in zip(pf,rf,strict=True):
   if time.time()>datetime.datetime.fromisoformat('2026-10-30T15:32:40+00:00').timestamp():raise TimeoutError('P5 census Stage3 merge reserve')
   p=json.loads(pl);r=json.loads(rl);assert (p['trial'],p['id'])==(r['trial'],r['id'])
   if p['id'] not in ('P5','P5_NULL'):continue
   x=packetrow(p,r,'705_lane3',False);out.write(json.dumps(x,separators=(',',':'))+'\n');counts[p['id']]+=1
 audit=load(P/'SERIAL_COMPLETED.json');audit.append({'cohort':'705_lane3','status':'DONE','roles':dict(counts),'source_pins':[pin(pk),pin(rw)],'seconds':time.monotonic()-t});save('SERIAL_COMPLETED.json',audit);save('P5_PATH_RESOLUTION.json',{'requested_arm':'P5','initial650_path':'Contains only K0 reference; no P5 rows or P5 claim made from it.','resolved_completed705_path':str(base),'selection':'All saved P5/P5_NULL at this path, no output-selected subset.','counts':dict(counts),'seconds':time.monotonic()-t});clock('stage3_P5_checkpoint')
if __name__=='__main__':run()
