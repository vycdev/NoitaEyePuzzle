"""Rebuild the report from sealed streams in a fresh task-owned directory."""
import json,shutil,sys
from pathlib import Path
import check290,common,mass290,pipeline290,run297
original=check290.ROOT
stage=sys.argv[1]
plants=list(map(int,sys.argv[2].split(',')));nulls=list(map(int,sys.argv[3].split(',')))
target=original/'generated'/'clean_rebuild'/stage
assert not target.exists()
target.mkdir(parents=True)
for name in ('START.json',stage+'_INPUT_SEAL.json',stage+'_OUTPUT_SEAL.json'):shutil.copy2(original/name,target/name)
(target/'generated').mkdir()
for name in ('solver','evaluator','posterior'):shutil.copytree(original/'generated'/name,target/'generated'/name)
shutil.copy2(original/'generated'/f'{stage}_ROWS.json',target/'generated'/f'{stage}_ROWS.json')
for module in (check290,common,mass290,pipeline290,run297):module.ROOT=target
r=run297.report(stage,plants,nulls,replay=(stage!='REHEARSE'))
expected=json.loads((original/(stage+'_REPORT.json')).read_text())
assert r==expected
print('PASS clean report rebuild',stage)
