import json,datetime
from census693 import D
from check_full693 import independent_tables,independent_render,independent_resamples,independent_intervals
G=D/'generated';rows=[json.loads(x) for x in open(G/'pilot_own_rows.jsonl')];z=independent_tables(rows)
assert z==json.load(open(G/'PILOT_TABLES.json')) and independent_render(z)==(G/'PILOT_TABLES.md').read_text()
assert independent_intervals(independent_resamples(rows))==json.load(open(G/'PILOT_BOOTSTRAP.json'))
out={'status':'PASS','pilot_carriers':len(rows),'json_markdown_and_2000_intervals':'independent persisted-file equality','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(D/'PILOT_VERIFY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
