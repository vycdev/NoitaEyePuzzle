import json,time,datetime
from pathlib import Path
import main583 as m
m.clock('full pilot scoring start')
t=time.monotonic(); packets=[json.loads(x) for x in (m.G/'pilot_packets.jsonl').read_text().splitlines()];rows=[z for x in packets for z in m.score(x)];score=time.monotonic()-t
# Whole-group bootstrap cost is measured on pilot rows; slow oracle on one representative block.
t=time.monotonic();m.summary(rows);boot=time.monotonic()-t
t=time.monotonic();slow=m.score(packets[0],slow=True);verify=time.monotonic()-t;assert slow==rows[:8]
generation=json.loads((m.P/'PILOT.json').read_text())['elapsed_seconds'];forecast=2*(8*score+generation*8+boot+verify*8)
out={'status':'PASS' if forecast<5400 else 'BUDGET_STOP','blocks':8,'generation_plus_carrier_seconds':generation,'full_scoring_seconds':score,'bootstrap_seconds':boot,'one_block_slow_seconds':verify,'conservative_twice_full_seconds':forecast,'threshold_seconds':5400,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};m.save(m.P/'PILOT_FULL.json',out);m.clock('full pilot checkpoint');print(out,flush=True)
