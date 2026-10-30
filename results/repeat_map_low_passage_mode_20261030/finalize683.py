import json,pathlib,time,sys
from scan683 import clock
from consumer683 import consume,markdown,validate
D=pathlib.Path(__file__).parent;G=D/'generated'
clock('consumer_before');t=time.monotonic();rows=[json.loads(x) for x in open(G/'census_rows.jsonl')];validate(rows,{'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096});o=consume(rows,2000);(D/'TABLES.json').write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');(D/'TABLES.md').write_text(markdown(o));(D/'CONSUMER_TIMING.json').write_text(json.dumps({'seconds':time.monotonic()-t,'replicates':2000},indent=2)+'\n');clock('consumer_checkpoint')
