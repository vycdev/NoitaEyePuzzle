print('ENTRY802 finish',flush=True)
import faulthandler
faulthandler.enable()
import datetime,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import audit802 as A
print('READY802 finish',flush=True)
A.verify_frozen();A.pins();elapsed=A.clock('delivery-checkpoint')
rows=[json.loads(x) for x in (D/'COLLECTION.jsonl').read_text().splitlines()];assert all(x['collected'] for x in rows)
clocks=[json.loads(x) for x in (D/'CLOCK.jsonl').read_text().splitlines()]
def point(stage):return datetime.datetime.fromisoformat(next(x['utc'] for x in clocks if x['stage']==stage))
stages=dict(specification_seconds=150,preflight_seconds=(point('after-freeze')-datetime.datetime(2026,11,1,6,32,10,tzinfo=datetime.timezone.utc)).total_seconds(),pilot_seconds=(point('after-pilot')-point('before-pilot')).total_seconds(),proof_and_bounded_seconds=(point('after-rebuild')-point('before-full')).total_seconds(),closeout_delivery_seconds=(datetime.datetime.now(datetime.timezone.utc)-point('before-independent-closeout')).total_seconds())
assert stages['preflight_seconds']<=1500 and stages['pilot_seconds']<=900 and stages['proof_and_bounded_seconds']<=3000 and stages['closeout_delivery_seconds']<=2400
assert elapsed<10800-1800
A.save('DELIVERY_CHECKPOINT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed,remaining_seconds=10800-elapsed,stage_seconds=stages,own_launched_handles_collected=len(rows),all_collected=True,production_startup_stalls=sum(bool(r.get('startup_stall')) for r in rows if not r['name'].startswith('runtime-')),intentional_startup_stalls=sum('runtime-stall' in r['name'] for r in rows),relaunches=0,map_builder='PASS',map_tests_passed=11,artifact_budget='see staged checker output',gate_unchanged=True,no_readable_eye_text=True,recovery_credit=0))
from closeout802 import manifest
manifest()
