"""Task-local accounting and exact input pins for the natural puzzle audit."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
BASE_OUT = ROOT / 'results/natural_redteam_1010_20261104'
OUT = Path(os.environ.get('NR1010_OUTPUT_ROOT',str(BASE_OUT))).resolve()
if OUT!=BASE_OUT and not OUT.is_relative_to(BASE_OUT/'generated'):
    raise ValueError('Reproduction outputs must stay under this task generated directory')
GEN = OUT / 'generated'
for directory in [OUT,GEN/'tmp',GEN/'cache']:directory.mkdir(parents=True,exist_ok=True)
LANE3 = Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
HIST = {'1000':'kalevala_tree_1000_20261104', '1002':'marathon72_1002_20261104',
        '1004':'finnish_natural_1004_20261104'}
START = dt.datetime.fromisoformat('2026-11-04T10:31:02+00:00')
SHAPE = [30,30,30,6,11,6,25,25,25]
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
for name in ('TMPDIR','TEMP','TMP','XDG_CACHE_HOME','PYTHONPYCACHEPREFIX'):
    os.environ[name] = str(GEN / ('cache' if 'CACHE' in name else 'tmp'))

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def digest(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def read(p):
    return json.loads(Path(p).read_text())

def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n')

def hist(step, name, generated=True):
    return LANE3/'results'/HIST[str(step)]/('generated' if generated else '')/name

def clock(stage, **kw):
    now=dt.datetime.now(dt.timezone.utc)
    row={'stage':stage,'utc':now.isoformat(),'awake_seconds':(now-START).total_seconds(),**kw}
    with (OUT/'CLOCK1010.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    return row

def pins():
    files=[]
    for step in HIST:
        base=ROOT/'results'/HIST[step]
        for name in ['PINS','MENU','COUNTS','GATE','FREEZE','BUILD','GATE_INPUT_SEAL','GATE_OUTPUT_SEAL']:
            for suffix in ['.json','.md']:
                p=base/f'{name}{step}{suffix}'
                if p.exists():files.append(p)
    files.extend(ROOT/p for p in ['scripts/efrt959_nulls.py','scripts/efrt959_null_extensions.py',
         'scripts/lfn981_null_kernel.cpp','scripts/lfn981_null_detect.cpp',
         'scripts/kt1000_menu.py','scripts/m72_1002_tree.py','scripts/m72_1002_extract.py',
         'scripts/m72_1002_counts.py','scripts/fn1004_tree.py','scripts/fn1004_counts.py',
         'scripts/fn1004_menus.py','scripts/fpm991_engine.cpp','scripts/a30fn993_engine.cpp'])
    files.extend(ROOT/p for p in ['scripts/fpm991_models.py','scripts/a30fn993_models.py',
         'scripts/m72_1002_models.py','scripts/m72_1002_nulls.py'])
    proposal=read(ROOT/'results'/HIST['1002']/'PROPOSALS1002.json')
    sources=proposal.get('sources',proposal.get('proposals',[]))
    for row in sources:
        if 'path' in row:
            p=ROOT/row['path']
            if '/generated/' in str(p):p=LANE3/row['path']
            files.append(p)
    records={}
    for p in sorted(set(files)):
        exists=p.exists()
        records[str(p)]={'exists':exists}
        if exists:
            records[str(p)].update(sha256=sha(p),bytes=p.stat().st_size,
              commit=(subprocess.check_output(['git','log','-1','--format=%H','--',str(p.relative_to(ROOT))],cwd=ROOT,text=True).strip() if p.is_relative_to(ROOT) and '/generated/' not in str(p) else 'ignored input: authenticated by source pin'))
    write(OUT/'PINS1010.json',{'start_utc':START.isoformat(),'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
      'files':records,'packet_metadata_only':{'sha256':'92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f','read':False,'hash':False},
      'spec_sha256':sha(OUT/'SPEC1010.md'),'source_records':sources,'source_code_read':False})
    clock('STAGE0_PINS_SEALED',files=len(records))

if __name__=='__main__':pins()
