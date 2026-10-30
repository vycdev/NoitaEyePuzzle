"""Full rerun into empty ignored storage, using a new measured execution clock."""
import shutil
from datetime import datetime,timezone
from pathlib import Path
import sweep520 as s
import continue520 as c
origin=Path(__file__).resolve().parent
target=origin/'generated'/'full_reproduction'
if target.exists():raise SystemExit('Remove or rename the previous owned full_reproduction directory first.')
target.mkdir(parents=True); (target/'generated').mkdir()
shutil.copyfile(origin/'PILOT.json',target/'PILOT.json')
s.D=c.D=target;s.GEN=c.GEN=target/'generated';s.START=c.START=datetime.now(timezone.utc)
c.execute()
assert (target/'STATUS.json').exists()
assert (target/'SEAL.json').read_text()==(origin/'SEAL.json').read_text()
assert (target/'SUMMARY.json').read_text()==(origin/'SUMMARY.json').read_text()
assert (target/'CERTIFICATES.json').read_text()==(origin/'CERTIFICATES.json').read_text()
print('PASS: full independent replay, sealed table, summary and certificates match')
