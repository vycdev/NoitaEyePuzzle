"""Post-seal clean rerun into a new owned directory; no scientific changes."""
import sys,json,hashlib,re
from pathlib import Path
from pipeline import G,O,generate,export,finalize,canon,filepin,ROOT
from run import assert_pins
assert len(sys.argv)==2 and re.fullmatch('[A-Za-z0-9_]+',sys.argv[1])
p=json.loads((O/'PROTOCOL.json').read_text());assert_pins(p['pins']);d=G/('reproduce_'+sys.argv[1]);d.mkdir(exist_ok=False)
groups=[generate(t) for t in p['main_ids']];raw=d/'originals.json';raw.write_bytes(canon(groups)+b'\n');assert raw.read_bytes()==(G/'main_originals.json').read_bytes()
closed=d/'closed.jsonl';export(groups,closed);assert closed.read_bytes()==(G/'main_closed.jsonl').read_bytes()
r=finalize(closed,p['main_ids']);assert canon(r)==canon(json.loads((O/'MAIN.json').read_text()))
(d/'receipt.json').write_bytes(canon({'raw':filepin(raw),'closed':filepin(closed),'report_sha256':hashlib.sha256(canon(r)).hexdigest(),'match':True})+b'\n')
print('PASS: regenerated source, keys, nulls, measurements, and report match')
