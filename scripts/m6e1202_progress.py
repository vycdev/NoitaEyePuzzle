"""Read only step1202 own logs for concise elapsed and search diagnostics."""
import datetime as dt,json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1];g=root/'generated/m6e1202';r=root/'results/m16eye_1202_20261108';now=dt.datetime.now(dt.timezone.utc)
print('UTC',now.isoformat(),'charged_seconds',round((now-dt.datetime.fromisoformat('2026-11-08T14:50:00+00:00')).total_seconds(),1))
logs=[p for p in(g/'logs').glob('*.log')if re.match(r'(?:matched_|pilot_\d|tail_|eye_)',p.stem)]
active=[p for p in logs if not p.with_suffix('.monitor.json').exists()]
for p in sorted(active or logs,key=lambda p:p.stat().st_mtime)[-2:]:
 op=g/'outputs'/(p.stem+'.json')
 if not active and op.exists():
  x=json.loads(op.read_text());print(p.stem,x.get('status'),'seconds',x.get('seconds'),'depth',x.get('max_depth'))
 else:
  progress=[x for x in p.read_text().splitlines()if x.startswith('PROGRESS')];print(p.stem,progress[-1]if progress else'No search diagnostic yet')
