"""Exact-path, read-only pin/copy bootstrap; no target input loader."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import json,hashlib,datetime,subprocess
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
files={
 'results/formulaic_forms_20261102/': ['observe901.py','keys901.py','keys879.cjs','observer899.cpp','source901.cpp','inverse901.cpp'],
 'results/formulaic_forms_20261102/vendor/':['core751.cpp','walk770.cpp','core759.cpp','native879.cpp','laws879.py','codec878.py','common770.py'],
 'results/record_window_redteam3_20261102/':['source901.py','finalize901.py'],
 'results/mapw_redteam2_20261102/':['rebuild892.py'],
 'results/opening_depth_map2_20261102/':['renderer893.py','pinned893.py','study906.py'],
 'results/record_window_20261102/':['source894.py','law894.py','settings894.py'],
}
rows=[]
for directory,names in files.items():
 for name in names:
  old=ROOT/directory/name;dst=P/('vendor' if '/vendor/' in directory else 'pinned')/name;dst.parent.mkdir(exist_ok=True)
  raw=old.read_bytes();dst.write_bytes(raw)
  rows.append(dict(source=str(old.relative_to(ROOT)),copy=str(dst.relative_to(ROOT)),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
start=dict(start_utc='2026-11-02T15:13:16+00:00',hard_awake_seconds=12600,numerical_seconds_limit=3600,max_workers=2,worker_policy='one serial Python numerical worker; one Node or compiler child only, no overlapping workers',owned=['results/map_transport_20261102/','notes/MAP_TRANSPORT_20261102.md','notes/pending/step914_IDEAS_ROWS.md'],input_allowlist=list(files),public_books='/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json',saved_control='results/formulaic_forms_20261102/generated/control/packets.jsonl',prohibited_inputs_read=False,inventory_note='Initial filename-only inventory inadvertently ranged over results and displayed prohibited directory names; no content from either prohibited directory was read, hashed, imported or used. Subsequent access uses exact paths only.')
(P/'START.json').write_text(json.dumps(start,indent=2)+'\n')
(P/'PINS.json').write_text(json.dumps(dict(git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),copies=rows),indent=2)+'\n')
