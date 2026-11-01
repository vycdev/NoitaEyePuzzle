"""Administrative manifest/pin/accounting only; no construction or decoding."""
print('DELIVERY_ENTRY843', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import json
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime, timezone
D = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
def put(name, obj):
    (D/name).write_text(json.dumps(obj, sort_keys=True, indent=2)+'\n')
if not (D/'FROZEN_COMMIT.txt').exists():
    freeze = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
    (D/'FROZEN_COMMIT.txt').write_text(freeze+'\n')
    put('FROZEN_PINS.json', dict(commit=freeze,
        utc=datetime.now(timezone.utc).isoformat(),
        files={f: dict(sha256=hashlib.sha256((D/f).read_bytes()).hexdigest(),
                       bytes=(D/f).stat().st_size) for f in
               ('PROOF.md','PROTOCOL.md','study843.py','supervise843.py','delivery843.py')}))
else:
    files = []
    for p in sorted((D/'generated').rglob('*')):
        if p.is_file():
            raw = p.read_bytes()
            files.append(dict(path=str(p.relative_to(D)), bytes=len(raw),
                              sha256=hashlib.sha256(raw).hexdigest()))
    put('GENERATED_MANIFEST.json', dict(files=files, total_bytes=sum(x['bytes'] for x in files)))
    cp = D/'CHECKPOINT_COMPLETE.json'
    if not cp.exists():
        cp = max(D.glob('CHECKPOINT_*.json'), key=lambda p: p.stat().st_mtime)
    data = json.loads(cp.read_text())
    delivery = dict(rows=0, labels=100000, transitions=100000,
                    pairs=0, graph=0, parser=10000, bytes=50000000)
    total = {k: data['counts'][k]+delivery[k] for k in delivery}
    put('DELIVERY_ACCOUNTING.json', dict(utc=datetime.now(timezone.utc).isoformat(),
        last_checkpoint=cp.name, actual_counts=data['counts'], delivery_reserve=delivery,
        conservative_totals=total, measured_supervised_cpu=data['measured_cpu'],
        inclusive_cpu_charge=data['conservative_cpu'],
        inclusive_cpu_rounded_up=5*((int(data['conservative_cpu'])+4)//5+1),
        owned_handles=data['owned_handles'], all_collected=data['all_collected'],
        manifest_bytes_hashed=sum(x['bytes'] for x in files),
        qualification='Byte reserve must cover this manifest scan and administrative delivery.'))
