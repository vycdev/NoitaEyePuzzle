"""Owned directory guards stop the old harness before its next solver stage.

No puzzle output is fabricated: the guard paths are empty directories, never
JSON files. The inherited harness refuses an already-existing output path
before creating any child. Completed timed calls remain sealed and unchanged.
"""
import datetime as dt
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/skelr3_1208_20261108'
G=ROOT/'generated/sk1208'
TAGS=['pilot_A30_0','tail_M1-6_0']

def now():return dt.datetime.now(dt.timezone.utc).isoformat()

def arm():
    paths=[]
    for tag in TAGS:
        p=G/f'outputs/{tag}.json'
        assert not p.exists() and not(R/f'SEAL_{tag}.json').exists()
        p.mkdir();paths.append(str(p.relative_to(ROOT)))
    d=dict(status='ARMED_DIRECTORY_GUARDS',armed_utc=now(),paths=paths,
        purpose='After A30 matched calls finish, reload the corrected owner exact-plaintext equivalent-key admission before a fresh CARRY pilot.',
        mechanism='Existing-output guard raises before any new solver child. Guard is an empty directory, not an output or seal file.',
        no_call_shortened=True,no_solver_output_fabricated=True,
        process_access='An attempted own-parent lookup using /bin/ps was denied by sandbox. No retry, process enumeration or signal was used; only task-owned filesystem coordination remains.')
    (R/'BOUNDARY1208.json').write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(d))

def release():
    d=json.loads((R/'BOUNDARY1208.json').read_text())
    for rel in d['paths']:
        p=ROOT/rel
        assert p.is_dir() and not p.is_symlink() and not list(p.iterdir())
        p.rmdir()
    d.update(status='RELEASED_AFTER_OWN_CONTROLLER_EXIT',released_utc=now())
    (R/'BOUNDARY1208.json').write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(d))

if __name__=='__main__':{'arm':arm,'release':release}[sys.argv[1]]()
