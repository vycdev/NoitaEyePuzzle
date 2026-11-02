"""Owned copies and immutable input pins; never touches live jobs or Eye arrays."""
from pathlib import Path
import json,hashlib,subprocess,datetime,time,shutil
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/a27_speed_20261102';G=R/'generated';G.mkdir(parents=True,exist_ok=True)
if (R/'PACKAGES.json').exists():raise SystemExit('One-time authoring snapshot only. Use REPRODUCE.md with the committed final946 sources; do not overwrite final implementations.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
t=time.monotonic();start='2026-11-02T22:07:17+00:00'
files=[]
for pat in ['a30_speed942*','b2_repair941*','h3_fullkey926*','short_rule_crib*','b2_redteam937*','a30_legal_gate936*','a30_legal4_939*']:files+=list((ROOT/'scripts').glob(pat))
for name in ['a30_speed_20261102','b2_engine_repair_20261102','h3_fullkey_20261102','short_rule_crib_20261102','b2_engine_redteam_20261102']:
 files +=[p for p in (ROOT/'results'/name).iterdir()if p.is_file()]
files +=[ROOT/'results/small_key_longjob_20261102'/n for n in ['READABILITY_V3.md','READABILITY_FREEZE.json','readability917.py','source917.py','filler917.py','salad917.py']]
write(R/'PINS.json',{str(p.relative_to(ROOT)):sha(p)for p in files})
write(R/'START.json',dict(start_utc=start,initial_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),step=946,lane=1,awake_cap_seconds=12600,numerical_cap_seconds=6000,numerical_workers=1,seed_range=[946000000,946999999],synthetic_only=True,owned=['scripts/a27_speed946*','results/a27_speed_20261102/','notes/A27_SPEED_20261102.md','notes/IDEAS.md','derived research map'],forbidden_reads=['data/derived/messages.json','raw Eye ciphertext','private fixture','live longjob work','lane3 clone'],old_sources_read_only=True))
for stem in ['common.py','native.py','reference.py','physical.py','collect.py','engine.cpp','longjob.py','jobcollect.py']:
 s=(ROOT/f'scripts/a30_speed942_{stem}').read_text().replace('a30_speed942','a27_speed946')
 if stem=='common.py':s=s.replace('results/a30_speed_20261102','results/a27_speed_20261102').replace('2026-11-02T21:25:08+00:00',start)
 if stem=='collect.py':s=s.replace('A==30','A==27').replace('A=30','A=27')
 (ROOT/f'scripts/a27_speed946_{stem}').write_text(s)
for src,dst in [('results/b2_engine_repair_20261102/search941_R_OFF.cpp','baseline941.cpp'),('scripts/h3_fullkey926_search.cpp','baseline926.cpp'),('scripts/b2_redteam937_independent.cpp','independent937.cpp'),('results/small_key_gate2_20261102/source759_904.cpp','source759.cpp')]:shutil.copyfile(ROOT/src,ROOT/f'scripts/a27_speed946_{dst}')
# Shared source generator/scorer code is copied, with only imports/paths changed.
for stem in ['filler','source','readability','salad']:
 s=(ROOT/f'results/small_key_longjob_20261102/{stem}917.py').read_text()
 for old,new in [('common917','a27_speed946_sourcecommon'),('filler917','a27_speed946_filler'),('source917','a27_speed946_source'),('salad917','a27_speed946_salad')]:s=s.replace(old,new)
 (ROOT/f'scripts/a27_speed946_{stem}.py').write_text(s)
s=(ROOT/'results/small_key_longjob2_20261102/iarc918.py').read_text().replace('from common918 import *','from a27_speed946_sourcecommon import *');(ROOT/'scripts/a27_speed946_iarc.py').write_text(s)
for bid in [11,84]:shutil.copyfile(ROOT/f'results/h3_fullkey_20261102/generated/pins/books/text{bid}.txt',G/f'books/text{bid}.txt') if (G/'books').exists() else None
(G/'books').mkdir(exist_ok=True)
for n in ['text11.txt','text84.txt','lex27.json','lm27.npy']:shutil.copyfile(ROOT/'results/h3_fullkey_20261102/generated/pins/books'/n,G/'books'/n)
for src,dst in [('results/h3_fullkey_20261102/generated/pins/904/OPENINGS.json','OPENINGS.json'),('results/small_key_gate2_20261102/CALIBRATION.json','CALIBRATION.json')]:shutil.copyfile(ROOT/src,G/dst)
shutil.copyfile(ROOT/'results/small_key_longjob_20261102/READABILITY_FREEZE.json',R/'READABILITY_FREEZE.json')
shutil.copyfile(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md',R/'READABILITY_V3.md')
fold=[]
for p in sorted((ROOT/'notes/pending').glob('step*_IDEAS_ROWS.md')):
 s=p.read_text();fold.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)));ledger=ROOT/'notes/IDEAS.md';ledger.write_text(s.replace('../../results/','../results/')+'\n\n'+ledger.read_text());p.unlink()
write(R/'LEDGER_FOLD.json',fold)
write(R/'SETUP.json',dict(seconds=time.monotonic()-t,pins=len(files),folded=len(fold),port='942 exact source; alphabet remains explicit frozen argument; no algorithm change'))
