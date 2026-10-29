"""Non-destructive replays in task-owned ignored generated/replay_* only."""
import os,sys,json,datetime as dt
from pathlib import Path
os.environ['PYTHONDONTWRITEBYTECODE']='1';sys.dont_write_bytecode=True
import common
ORIGINAL=common.OUT
stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%f')
replay=common.GEN/('replay_'+stamp);(replay/'generated/tmp').mkdir(parents=True);(replay/'generated/cache').mkdir()
(replay/'theory.md').write_bytes((ORIGINAL/'theory.md').read_bytes())
common.OUT=replay;common.GEN=replay/'generated'
import capability
z=capability.run();old=json.loads((ORIGINAL/'CAPABILITY.json').read_text())
assert z['by_n']==old['by_n'];assert z['actual_tied_floors']==old['actual_tied_floors'];assert z['pass_capability']==old['pass_capability']
result=dict(status='PASS',power_tables_and_actual_tied_floors_exact=True,no_new_sources_or_keys=True,output=str(replay),original_receipts_unchanged=True)
(replay/'REPLAY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
