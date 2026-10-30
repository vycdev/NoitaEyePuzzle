"""Exact-path static dependency authentication; no scientific packets read."""
import datetime as dt, hashlib, json, os, shutil
from pathlib import Path
D=Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
START=dt.datetime(2026,10,30,5,24,16,tzinfo=dt.timezone.utc)
def save(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def check(p,q):
 z=pin(p);assert (z['bytes'],z['sha256'])==(q['bytes'],q['sha256']),str(p);return z
P=ROOT/'results/marathon27_opening_tree_20261030'; pins=[]
f=json.loads((P/'FREEZE.json').read_text()); closure=json.loads((P/'INPUT_CLOSURE.json').read_text())
# Freeze precedes reading/executing any copied scientific implementation.
for q in f['pins']:
 p=ROOT/q['path'];pins.append(check(p,q))
for q in closure['files']:
 p=ROOT/q['path'];pins.append(check(p,q))
# Public books MUST be read from main checkout, at the named paths.
for q in closure['files']:
 if q['path'].endswith('.txt'):pins.append(check(Path('/Users/vycdev/code/NoitaEyePuzzle')/q['path'],q))
A=ROOT/'results/protected_block_null_complete_audit_20261030'
a=json.loads((A/'SOURCE_PINS.json').read_text())
for name,q in a['pins'].items():
 if name in ('block_null.cjs','encoders.cjs','INPUT_CLOSURE.json','PROTOCOL.json','FREEZE.json'):pins.append(check(Path(q['path']),q))
for rel in ['notes/PROTECTED_BLOCK_NULL_COMPLETE_AUDIT_20261030.md','notes/PRODUCTION_NULL_COMPLETION_PROFILE_20261030.md','notes/MARATHON27_OPENING_TREE_20261030.md']:
 pins.append(pin(ROOT/rel))
for name in ['construction.py','tiny_oracle.py','direct_enumerator.py']:pins.append(pin(A/name))
C=ROOT/'results/production_null_completion_profile_20261030'
for name in ['PROTOCOL.json','SOURCE_PINS.json','calculation.py','carriers.py']:pins.append(pin(C/name))
save(D/'SOURCE_PINS.json',dict(static_only=True,pins={p['path']:p for p in pins},source='461 B0 source + RA12 +393 K0; literal393 fixed-endpoint null',copied_from=str(P),no_saved_packet_read=True))
for name in ['source.cjs','tc109.cjs','core.cjs','encoders.cjs','counters.py','physical_base.py']:
 shutil.copyfile(P/name,D/name)
physical=D/'physical_base.py'
physical.write_text('\n'.join(line.rstrip() for line in physical.read_text().splitlines())+'\n')
shutil.copyfile(Path(a['pins']['block_null.cjs']['path']),D/'block_null_pinned.cjs')
save(D/'INPUT_CLOSURE.json',closure)
save(D/'START.json',dict(start_utc=START.isoformat(),deadline_utc=(START+dt.timedelta(seconds=14400)).isoformat(),delivery_reserve_seconds=1200,workers=1,threads=1,clock='full UTC elapsed charged as awake; owner nonsleeping Mac',owned=[str(D), 'notes/PROTECTED_BLOCK_NULL_HORIZON_QUOTIENT_STUDY_20261030.md','notes/pending/step506_IDEAS_ROWS.md']))
print('PASS static dependency pins',len(pins))
