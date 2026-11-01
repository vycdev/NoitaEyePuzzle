"""One-time pre-outcome sealing; refuses a second freeze."""
import hashlib,json,datetime,sys
from pathlib import Path
D=Path(__file__).resolve().parent
if (D/'FREEZE.json').exists(): raise SystemExit('no reseal')
names=sorted([p.name for p in D.glob('*.py')]+['PROOF.md','PROTOCOL.md','STATIC_CHECK.json'])
start=datetime.datetime.fromisoformat('2026-11-01T22:27:14+00:00')
now=datetime.datetime.now(datetime.timezone.utc)
if (now-start).total_seconds()>45*60: raise SystemExit('45-minute independent seal missed')
record=dict(start_utc=start.isoformat(),seal_utc=now.isoformat(),elapsed=(now-start).total_seconds(),
            source_sha256={name:hashlib.sha256((D/name).read_bytes()).hexdigest() for name in names},
            historical_S2_read=False,physical_outcomes_before_freeze=0,
            known_exposure='Task headline/literal domain; generic historical ledger delivery counts only; no detailed S2 proof/code/receipt.',
            static_corrections='Before sole freeze: bounded C name scans and repeated control preparations; list-valued stream parser mode; cap0 admission before recipe generation; arithmetic includes both A and B group scans. No physical test was run or credited.',
            cpu_initial=1110,cpu_premain=1140,cpu_actual_six_plus_fixed=990)
(D/'FREEZE.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
print(json.dumps(record,sort_keys=True))
