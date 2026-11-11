"""Frozen TCTIME job storage and puzzle primitives, with no answer paths."""
from tt1298_common import *
G=Path(os.environ.get('TT1298_JOB_STORAGE',str(ROOT/'results/tctime_1298/generated'))).resolve()
assert G.is_relative_to(ROOT)
R=G
for d in ('tmp','cache','inputs','outputs','state','books'):(G/d).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
defs(ROOT/'scripts/tq1283_common.py',{'write','dump','event'},globals())
def clock(stage,solver=False,**kw):
    free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,free_bytes=free,**kw))
    if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return time.monotonic()
