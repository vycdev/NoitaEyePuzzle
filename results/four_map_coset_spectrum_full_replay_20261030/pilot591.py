import json,time,hashlib
from pathlib import Path
import replay591 as r
start=time.monotonic(); root=r.G/'pilot_route';root.mkdir(parents=True,exist_ok=True)
h=list(range(83));g=list(range(1,83))+[0];m=r.plant(h,g);m=[{x:z for x,z in v.items() if x<n} for v,n in zip(m,(20,21,22,20))]
records=[{'id':i+1,'i':1,'j':2,'offset':o,'arrows':list(v.items())} for i,(o,v) in enumerate(zip((-25,5,10,40),m))]
source=root/'mock.json';r.save(source,[{'ignored':'record0'}]+records+[{'ignored':'record5'}]); extracted=r.bounded_records(source);assert extracted==json.loads(json.dumps(records));mm=[dict(o['arrows']) for o in extracted]
r.route_control(); spec=r.signatures(mm,83); assert not any(r.reject(mm,83));route={'projection':extracted,'spectra':spec,'comparison':{'count':sum(map(len,mm)),'match':spec==r.signatures(m,83)},'report':f"{sum(map(len,mm))} arrows, {len(spec)} components, {'UNRESOLVED' if not r.reject(mm,83)[0] else 'REFUTED'}"};r.save(root/'output.json',route)
back=json.loads((root/'output.json').read_text());assert back==route and r.signatures([dict(o['arrows']) for o in back['projection']],83)==back['spectra'] and back['comparison']['match']
elapsed=time.monotonic()-start; ctrl=json.loads((r.R/'CONTROLS.json').read_text()); forecast=2*(ctrl['elapsed_seconds']+elapsed)+1200;assert forecast<10800
r.save(r.R/'PILOT.json',{'serialized_reader_projection_spectra_witness_comparison_report_rebuild':'pass','largest_arrows':83,'elapsed_seconds':elapsed,'forecast_including_control_and_reserve':forecast,'control_harness_fix':'identity generator changed to a single 83-cycle after pilot assertion; controls rerun in full','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
