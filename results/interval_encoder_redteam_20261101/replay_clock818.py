print('REPLAY_CLOCK_818',flush=True)
"""Metadata only. Copy into a fresh faabcfa2 source export before later replay."""
import json,time
from datetime import datetime,timezone
from pathlib import Path
D=Path(__file__).resolve().parent
assert not list(D.glob('RUNTIME_*.json')) and not list(D.glob('LABELS_*.json'))
assert not (D/'generated/controls_v1').exists()
old=json.loads((D/'START.json').read_bytes()); original=dict(old)
now=datetime.now(timezone.utc).isoformat()
old.update(start_utc=now,monotonic=time.monotonic(),replay=True,original_start=original)
(D/'START.json').write_text(json.dumps(old,sort_keys=True,indent=2)+'\n')
print(now,flush=True)
