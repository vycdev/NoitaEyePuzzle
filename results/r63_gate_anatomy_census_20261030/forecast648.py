import json,time,datetime
from pathlib import Path
p=Path('results/r63_gate_anatomy_census_20261030')
a=json.loads((p/'PILOT.json').read_text());s=json.loads((p/'PILOT_SLOW.json').read_text())
# Fourfold pilot slow recount covers 16 validation blocks. Full shape bootstrap is
# timed separately; the 4-block pilot is conservatively multiplied by 128.
seconds=2*(a['pilot_seconds']*128+4*s['slow_discovery_seconds']+3*a['bootstrap_full_shape_seconds'])+1200
x={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'twice_full_forecast_plus_1200_reserve':seconds,'less_than_5400':seconds<5400,'fits_remaining_cap':time.time()+seconds<1793366076,'inputs':{'pilot_seconds':a['pilot_seconds'],'slow_12_carriers_seconds':s['slow_discovery_seconds']}}
(p/'FORECAST.json').write_text(json.dumps(x,indent=2)+'\n');print(json.dumps(x));assert x['less_than_5400'] and x['fits_remaining_cap']
