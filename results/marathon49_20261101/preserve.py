"""Delivery-only original Git object/source preservation; no science."""
import os, sys, signal, faulthandler, json, hashlib, subprocess, time
from pathlib import Path
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),TMP=str(ROOT/'generated/tmp'),
                  TEMP=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'))
signal.alarm(0)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):
    signal.setitimer(timer,0)
faulthandler.enable()
print('ENTRY858_PRESERVE',flush=True)
BEGIN = datetime(2026,11,1,21,39,44,tzinfo=timezone.utc).timestamp()
if time.time() >= BEGIN+10800:
    raise SystemExit('HARD_DEADLINE')


def git(*args):
    return subprocess.check_output(['git','-c','maintenance.auto=false','-c','gc.auto=0',
             '-c','pack.threads=1','-c','index.threads=1',*args],cwd=REPO)


def write(name, obj):
    (ROOT/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')


mode = sys.argv[1]
head = git('rev-parse','HEAD').decode().strip()
now = datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
paths = ['notes/MARATHON49_20261101.md','notes/pending/step858_IDEAS_ROWS.md',
         'results/marathon49_20261101']
if mode == 'freeze':
    if (ROOT/'FREEZE.json').exists():
        raise SystemExit('NO_FREEZE_OVERWRITE')
    raw = git('cat-file','commit',head)
    if hashlib.sha1(b'commit '+str(len(raw)).encode()+b'\0'+raw).hexdigest()!=head:
        raise SystemExit('RAW_GIT_OBJECT_MISMATCH')
    (ROOT/'ORIGINAL_CATALOGUE_COMMIT.txt').write_bytes(raw)
    names = git('ls-tree','-r','--name-only',head,'--',*paths).decode().splitlines()
    pins = []
    for name in names:
        if '/generated/' in name:
            raise SystemExit('GENERATED_FILE_COMMITTED')
        b = git('show',head+':'+name)
        pins.append(dict(path=name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                    git_blob=git('rev-parse',head+':'+name).decode().strip()))
    write('FREEZE.json',dict(kind='CATALOGUE_SOURCE_FREEZE_NOT_SCIENTIFIC',
          utc=now,original_start_utc='2026-11-01T21:39:44Z',original_commit=head,
          original_checkout='2ea546ffcf294ff55eca8aea62469301c52b4112',
          raw_commit_sha256=hashlib.sha256(raw).hexdigest(),source_pins=pins,
          scientific_freeze=None,scientific_authorization=False,
          outcomes_before_catalogue_commit='administrative checks and owned rehearsal ONLY; no science'))
elif mode == 'delivery':
    frozen = json.loads((ROOT/'FREEZE.json').read_text())
    pins = []
    files = [REPO/paths[0],REPO/paths[1]]
    files += [p for p in ROOT.iterdir() if p.is_file() and p.name not in ('DELIVERY.json','LINEAGE.json')]
    for p in sorted(files):
        b = p.read_bytes()
        pins.append(dict(path=str(p.relative_to(REPO)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    write('DELIVERY.json',dict(utc=now,delivery_parent=head,
          original_catalogue_commit=frozen['original_commit'],science_freeze=None,
          status='CATALOGUE_ONLY_PARTIAL_NEWNESS_SHORTFALL',source_and_receipt_pins=pins,
          awake_seconds=time.time()-BEGIN,shared_paths_modified=False,
          science='ALL_SCREENS_UNSELECTED_UNRUN',checks='CHECKS.txt',
          final_commit='reported by executor after commit; cannot self-reference a Git object'))
elif mode == 'lineage':
    frozen = json.loads((ROOT/'FREEZE.json').read_text())
    rows = []
    for line in git('log','--format=%H %s','--all','--',*paths).decode().splitlines():
        rows.append(line)
    write('LINEAGE.json',dict(utc=now,current_head=head,
          original_catalogue_commit=frozen['original_commit'],
          original_raw_object_preserved=True,task_path_history=rows,
          scientific_rerun=False))
else:
    raise SystemExit('UNKNOWN_MODE')
print(json.dumps(dict(mode=mode,utc=now,head=head),sort_keys=True))
