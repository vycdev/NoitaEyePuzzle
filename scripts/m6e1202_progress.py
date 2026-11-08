"""Read only step1202 own logs for concise elapsed and search diagnostics."""
import datetime as dt,json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1];g=root/'generated/m6e1202';r=root/'results/m16eye_1202_20261108'
print('UTC',dt.datetime.now(dt.timezone.utc).isoformat())
for p in sorted((g/'logs').glob('*.log'),key=lambda p:p.stat().st_mtime)[-2:]:
 lines=p.read_text().splitlines();progress=[x for x in lines if x.startswith('PROGRESS')]
 print(p.stem,progress[-1]if progress else (lines[-1][:180]if lines else'No diagnostic yet'))
