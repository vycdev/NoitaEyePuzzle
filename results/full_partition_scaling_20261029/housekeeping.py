"""Relocate own early bytecode and manifest only this task's ignored outputs."""
import datetime
import importlib.util
import json
from pathlib import Path
import shutil
from common import ROOT,REPO,clock,digest,save

def main():
    clock('artifact_housekeeping_before');start=json.loads((ROOT/'START.json').read_text())
    start_epoch=datetime.datetime.fromisoformat(start['utc']).timestamp();moved=[];historical=[]
    own=ROOT/'__pycache__';destination=ROOT/'generated/early_bytecode/task'
    if own.exists():
        destination.parent.mkdir(parents=True,exist_ok=True)
        for path in own.iterdir():
            if path.is_file():moved.append(dict(source=str(path.relative_to(REPO)),size=path.stat().st_size,sha256=digest(path)))
        if destination.exists():raise RuntimeError('refuse to overwrite prior relocated cache')
        shutil.move(str(own),str(destination))
    for module in ['results/differential_crib_solver_20261029/model.py',
                   'results/full_partition_information_bound_20261029/census.py',
                   'results/soft_prior_crib_solver_20261029/objective.py']:
        path=Path(importlib.util.cache_from_source(str(REPO/module)))
        if not path.exists():continue
        row=dict(path=str(path.relative_to(REPO)),mtime_utc=datetime.datetime.fromtimestamp(path.stat().st_mtime,datetime.timezone.utc).isoformat(),
                 after_start=path.stat().st_mtime>=start_epoch)
        if row['after_start']:
            target=ROOT/'generated/early_bytecode'/Path(module).parent.name/path.name
            target.parent.mkdir(parents=True,exist_ok=True)
            row['sha256']=digest(path);row['size']=path.stat().st_size
            shutil.move(str(path),str(target));row['relocated_to']=str(target.relative_to(REPO))
        historical.append(row)
    save('CACHE_HOUSEKEEPING.json',dict(early_default_bytecode_deviation=True,own_caches_moved=moved,
        exact_allowlisted_historical_cache_metadata=historical,
        subsequent_policy='PYTHONDONTWRITEBYTECODE=1 for all resumed and closeout commands; shared venv caches not altered.',
        source_code_untouched=True))
    # Preserve the original compact frozen posterior source in Git as well as
    # its original generated snapshot referenced by the amendment.
    shutil.copyfile(ROOT/'generated/frozen_posterior_v1.py',ROOT/'posterior_v1_frozen.py')
    files=[]
    for path in sorted((ROOT/'generated').rglob('*')):
        if path.is_file():files.append(dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=digest(path)))
    save('GENERATED_MANIFEST.json',dict(files=files,total_files=len(files),total_bytes=sum(x['bytes'] for x in files)))
    save('HOUSEKEEPING_CHECKPOINT.json',clock('artifact_housekeeping_checkpoint'))
    print(dict(files=len(files),bytes=sum(x['bytes'] for x in files),own_cache_files=len(moved)))

if __name__=='__main__':main()
