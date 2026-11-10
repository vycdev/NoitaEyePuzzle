"""TCLONG practice-puzzle bookkeeping. No Eye input is accessed."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/tl1276'
R = ROOT / 'results/tclong_1276_20261110'
OLD = ROOT / 'results/tchorizon_1266_20261110'
START = '2026-11-10T20:23:10+00:00'
PIN = '7d913182f'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
for name in ('tmp', 'cache', 'frozen', 'inputs', 'outputs', 'snapshots'):
    (G / name).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
             'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1')
import ast, datetime as dt, hashlib, json, shutil, subprocess, time
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p, value):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + '.tmp')
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False)+'\n')
    os.replace(tmp, p)
def dump(name, value): write(R/(name+'.json'), value)
def pin(p):
    p = Path(p); b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def event(name, value):
    with (R/(name+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(), **value))+'\n')
def clock(stage, child=False):
    elapsed = (dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(START)).total_seconds()
    free = shutil.disk_usage(ROOT).free
    event('CLOCK', dict(stage=stage, elapsed_seconds=elapsed, free_bytes=free))
    assert elapsed < 14400, 'FOUR_HOUR_LIMIT'
    if child: assert free >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return 14400-elapsed
def blob(path, rev=PIN): return subprocess.check_output(['git','show',rev+':'+path], cwd=ROOT)
def setup_modules(scale):
    """Load pinned bytes, adapting owned storage and time expressions only."""
    import types
    frozen = G/'frozen'
    for row in read(R/'PINS.json')['files']:
        assert pin(ROOT/row['snapshot']['path']) == row['snapshot']
    sys.path.insert(0, str(frozen))
    source = (frozen/'nh1266_common.py').read_text()
    before = "ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/nh1266';R=ROOT/'results/tchorizon_1266_20261110'"
    assert source.count(before)==1
    source = source.replace(before, "ROOT=Path("+repr(str(ROOT))+");G=ROOT/'generated/tl1276';R=ROOT/'results/tchorizon_1266_20261110'")
    mod = types.ModuleType('nh1266_common'); mod.__file__=str(frozen/'nh1266_common.py')
    sys.modules[mod.__name__]=mod; exec(compile(source,mod.__file__,'exec'),mod.__dict__)
    # The puzzle adapter verifies original model/SAT/fold bytes before import.
    import nh1266_puzzle
    sat_source=(frozen/'tc1245_sat.py').read_text()
    timing=[('min(15,self.cap*.025)',f'min(15*{scale!r},self.cap*.025)'),
            ('self.elapsed()-self.last>3:',f'self.elapsed()-self.last>3*{scale!r}:')]
    for old,new in timing:
        assert sat_source.count(old)==1; sat_source=sat_source.replace(old,new)
    sat = types.ModuleType('tc1245_sat');sat.__file__=str(frozen/'tc1245_sat.py')
    sys.modules[sat.__name__]=sat;exec(compile(sat_source,sat.__file__,'exec'),sat.__dict__)
    source=(frozen/'nh1266_layered.py').read_text()
    timing=[("min(30,p['cap']*.08)",f"min(30*{scale!r},p['cap']*.08)"),
            ("min(120,p['cap']*.4)",f"min(120*{scale!r},p['cap']*.4)"),
            ("min(240,p['cap']*.45)",f"min(240*{scale!r},p['cap']*.45)"),
            ('max(.001,until-w.elapsed())',f'max(.001*{scale!r},until-w.elapsed())')]
    for old,new in timing:
        assert source.count(old)==1;source=source.replace(old,new)
    mod=types.ModuleType('nh1266_layered');mod.__file__=str(frozen/'nh1266_layered.py')
    sys.modules[mod.__name__]=mod;exec(compile(source,mod.__file__,'exec'),mod.__dict__)
    return mod
