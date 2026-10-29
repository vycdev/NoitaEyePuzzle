import sys,json
from pathlib import Path
import study_366 as s
if len(sys.argv)!=2:raise SystemExit('usage: reproduce_366.py NEW_EMPTY_DIRECTORY')
root=Path(sys.argv[1]).resolve()
if root.exists():raise SystemExit('destination must not exist')
if not root.is_relative_to(s.G):raise SystemExit('destination must be under task generated directory')
root.mkdir(parents=True);s.clock=lambda stage:0
for stage in ('pilot','main'):
 old=s.G/stage;js=json.loads((old/'jobs.json').read_text());p,rows=s.generate(js,root/stage);s.report_phase(root/stage,js,rows)
 for f in ('jobs.json','packets.jsonl','nulls.json','rows.json','draws.json','status.json','report.json'):assert (old/f).read_bytes()==(root/stage/f).read_bytes(),f
 print(stage,'PASS',len(js),flush=True)
