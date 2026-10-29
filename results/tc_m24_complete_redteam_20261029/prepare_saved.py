"""Prepare the saved-only step134 comparison; no new random draws."""
import json
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';G.mkdir(exist_ok=True)
old=Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/tc_leak_m_screen_20261029/generated/pilot_packets.jsonl')
rows=[json.loads(x) for x in old.open()]
selected=sum(([q for q in rows if q['id']==name][:8] for name in ['TC-m24-L3','UNIFORM-m24']),[])
assert len(selected)==16
(G/'saved.json').write_text(json.dumps(selected))
(G/'jobs.json').write_text(json.dumps([{k:q[k] for k in ['stage','id','m','level','c','trial']} for q in selected]))
