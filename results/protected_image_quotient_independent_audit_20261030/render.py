import os,json
from pathlib import Path
import audit
R=audit.ROOT; data=Path(os.environ.get('AUDIT_CENSUS_DIR',R/'generated/continuation_census')); out=Path(os.environ.get('AUDIT_OUTPUT_DIR',R)); rows=json.loads((data/'PROJECTIONS.json').read_text()); cmp=json.loads((out/'COMPARISON.json').read_text());
t=['# Exact numerical comparison','',f"Producer projection deviations: {len(cmp['deviations'])}.",'','| Carrier | Full P | q | Components | Lifts | Packet TV from global uniform at component stationarity |','|---|---:|---:|---|---:|---:|']
for r in rows:
 name=r['name'];t.append(f"| {name} | {r['feasible_P']} | {r['quotient_states']} | {r['full_components']} | {r['lifts']} | {cmp['carrier_checks'][name]['stationary_packet_tv']} |")
t+=['','For 2048 and 8192, the following bounds are exact symbolic upper bounds on full-state TV to the uniform reachable component, with lower bound zero. They do not certify the producer floating-point error estimate.','','| Carrier | Upper bound at h |','|---|---|']
for name,v in cmp['bounds_2048_8192'].items():t.append(f"| {name} | {v['formula']} |")
t+=['','Positive cap-failure bound: '+cmp['positive_cap_bound_proved']+'.',''];(out/'NUMERICAL_REPORT.md').write_text('\n'.join(t))
