"""All-carrier validation wrapper around the prospectively controlled slow return consumer."""
from runtime727 import *
import itertools
from slow727 import return_audit
clock('all_carrier_return_rebuild_before')
for item in json.loads((D/'FREEZE.json').read_text())['files']:
 p=D/item['path'];assert p.stat().st_size==item['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
def stream(p):
 with p.open() as f:
  for line in f:
   if line.strip():yield json.loads(line)
t=time.monotonic();pn=0
for packet,row in itertools.zip_longest(stream(G/'pilot_packets.jsonl'),stream(G/'pilot_rows.jsonl')):
 if packet.get('status')!='CAP':return_audit(packet['S'],row);pn+=1
pilot_seconds=time.monotonic()-t;forecast=pilot_seconds*5120/pn;remaining=clock('additional_return_validation_budget')
assert 2*forecast+1500<remaining,'BUDGET_EXCEEDED additionalvalidation'
save(D/'RETURN_VALIDATION_BUDGET.json',dict(status='PASS',pilot_carriers=pn,pilot_seconds=pilot_seconds,all_carrier_forecast_seconds=forecast,twice_plus_delivery=2*forecast+1500,remaining=remaining,scope='additionalvalidationonly; underlyingconsumeralreadyprospectivelycontrolled;no scientificsettingschanged'))
t=time.monotonic();n=caps=originals=0
for packet,row in itertools.zip_longest(stream(G/'main_packets.jsonl'),stream(G/'main_rows.jsonl')):
 assert packet is not None and row is not None and (packet['trial'],packet['id'])==(row['trial'],row['id'])
 if packet.get('status')=='CAP':caps+=1;continue
 return_audit(packet['S'],row);n+=1;originals+=not packet['id'].endswith('_NULL')
assert n+caps==5120 and originals==4096
save(D/'ALL_CARRIER_RETURN_REBUILD.json',dict(status='PASS',complete_carriers=n,originals=originals,nulls=n-originals,caps=caps,pair_records=36*n,seconds=time.monotonic()-t,scope='everyopening/fork,laghit/opportunity/first/risk,equalrunstart/end/length/lag/classification,36pairprimary/fullmaxima,dominant/rest,ties,8/13confinement; separatelywrittenpositionalsetconsumer',control_timing='underlying slow727.return_audit prospectively controlled before creditedpilot; this wrapper adds complete main validation after generation without changing estimators'))
clock('all_carrier_return_rebuild_checkpoint')
