import faulthandler
faulthandler.enable()
print('ENTRY step806 checkpoint',flush=True)
import time,json,calendar,sys,resource
from pathlib import Path
D=Path(__file__).resolve().parent
anchor=D/'generated'/'clock_anchor.json'
start=calendar.timegm(time.strptime('2026-11-01 07:27:05','%Y-%m-%d %H:%M:%S'))
if not anchor.exists():anchor.write_text(json.dumps({'monotonic_start_estimate':time.monotonic()-(time.time()-start),'basis':'UTC conservative start, monotonic subsequent deltas; owner states Mac never sleeps'})+'\n')
elapsed=time.monotonic()-json.loads(anchor.read_text())['monotonic_start_estimate']
rows=[json.loads(line) for line in (D/'RUNTIME.jsonl').read_text().splitlines()]
receipt={'stage':' '.join(sys.argv[1:]),'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'measured_awake_seconds':elapsed,'limit_seconds':10800,'collected_child_cpu_seconds':sum(r['child_cpu_seconds'] for r in rows),'collected_launches':len(rows),'all_children_collected':all(r['collected'] for r in rows)}
assert elapsed<10800 and receipt['collected_child_cpu_seconds']+10<900
with (D/'CLOCK.jsonl').open('a') as stream:stream.write(json.dumps(receipt,sort_keys=True)+'\n')
print(json.dumps(receipt))
