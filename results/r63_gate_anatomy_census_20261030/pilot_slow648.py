import json,time
import census648 as C
from slow648 import discover
start=time.monotonic(); packets=list(map(json.loads,(C.G/'pilot_packets.jsonl').read_text().splitlines()))
for p in packets:assert discover(p['S'])==p['H'],(p['trial'],p['id'])
elapsed=time.monotonic()-start
(C.ROOT/'PILOT_SLOW.json').write_text(json.dumps({'carriers':len(packets),'slow_discovery_seconds':elapsed},indent=2)+'\n');print(elapsed)
