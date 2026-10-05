import json
from pathlib import Path
paths=[Path('results/variable_unit_bidirectional_calibration_v1/controls.json'), *[Path(f'results/variable_unit_bidirectional_calibration_v1/case_{i}_result.json') for i in range(3)], Path('scratch/variable_unit_natural_calibration_v2/EN_result.json'), Path('scratch/variable_unit_natural_calibration_v2/FI_result.json')]
for p in paths:
 d=json.loads(p.read_text(encoding='utf-8'))
 if p.name=='controls.json':
  rows=d.get('oracle_cases',[]); print(p, 'status=',d.get('status'),'rows=',len(rows),'declared=',d.get('control_count'),'statuses=',{s:sum(x.get('result',{}).get('status')==s for x in rows) for s in sorted({x.get('result',{}).get('status') for x in rows})})
 else:
  r=d.get('solver_result',d.get('result',{})); print(p,'status=',r.get('status'),'nodes=',r.get('nodes'),'offsets=',r.get('placements',d.get('placements')),'producer_offsets_flag=',d.get('planted_offsets_exact'))
