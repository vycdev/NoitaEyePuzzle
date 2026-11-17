"""Initialize a clean FREQBANK replay checkout; refuses to replace receipts."""
import datetime as dt,json,shutil,time
from pathlib import Path
root=Path(__file__).resolve().parents[1];g=root/'generated/fb1385';r=root/'results/freqbank_1385_20261117'
assert not (r/'START.json').exists(),'Use a clean checkout for replay; existing receipts are preserved.'
for p in (g/'tmp',g/'cache',g/'inputs',g/'outputs',g/'banks',r):p.mkdir(parents=True,exist_ok=True)
free=shutil.disk_usage(root).free;assert free>=6*1024**3
(g/'.gitignore').write_text('*\n')
(r/'START.json').write_text(json.dumps(dict(start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),start_awake=time.clock_gettime(time.CLOCK_UPTIME_RAW),hard_cap_seconds=12600,free_bytes=free,workers=2,threads_per_worker=1),indent=2)+'\n')
