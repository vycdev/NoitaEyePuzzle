"""One exclusive numerical phase; each phase may own at most two workers.

All later controller launches use this entry point, including replay/checks.
Waiting for this repository-local lock consumes no numerical worker.
"""
import sys,fcntl,runpy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
G=ROOT/'generated/tk1234';G.mkdir(parents=True,exist_ok=True)
with (G/'numerical_phase.lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    if sys.argv[1]=='py':exec(compile(sys.argv[2],'<owned-phase>','exec'),{'__name__':'__main__'})
    elif sys.argv[1]=='script':
        script=(ROOT/sys.argv[2]).resolve();assert script.parent==ROOT/'scripts' and script.name.startswith('tk1234_');sys.argv=sys.argv[2:];runpy.run_path(str(script),run_name='__main__')
    else:raise SystemExit('Use py CODE or script scripts/tk1234_NAME.py ARGS')
